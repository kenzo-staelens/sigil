import contextlib
import logging
import sys
from argparse import Namespace
from collections.abc import Callable
from pathlib import Path

from sigil.models import ExitCodes, LibArgParser, ParserConfig
from sigil.script_sources import ScriptSource

from .builder import COMMAND_DEST_FMT

_logger = logging.getLogger(__name__)

class ScriptLoader:
    def __init__(
        self,
        config_root: Path | str | None,
        script_source: ScriptSource | type[ScriptSource]
    ):
        if config_root is not None:
            config_root = Path(config_root)
        self.config_root = config_root
        if isinstance(script_source, type):
            script_source = script_source()
        self.script_source = script_source

    def _get_next_parser_name(self, args: Namespace, target: str, parser: ParserConfig):
        # get the name of the next subcommand
        if target != 'root':
            # normal case a subcommand just points to the next arg
            _target = COMMAND_DEST_FMT % target
        else:
            # root is a special case because the top level parser
            # is required to be called root (id, not name parameter)
            # therefore root needs to grab the next part by name instead
            _target = COMMAND_DEST_FMT % parser.name
        return getattr(args, _target)

    # get_scripts rewritten around merged subcommands.
    # An inheriting command has ONE subparsers action holding its own and the
    # inherited subcommands (see Builder._collect_subcommands), so the chosen
    # subcommand is read from the command's own dest and then looked up in the
    # own tree first, then in the inherited trees.
    @classmethod
    def _has_subcommands(cls, node: ParserConfig) -> bool:
        return bool(node.subparsers) or any(
            cls._has_subcommands(lib) for _, lib in node.inherited
        )

    @classmethod
    def _find_owner(cls, node: ParserConfig, name: str) -> ParserConfig | None:
        # same precedence as Builder._collect_subcommands
        if name in node.subparsers:
            return node
        for _, lib in node.inherited:
            if owner := cls._find_owner(lib, name):
                return owner
        return None

    def _node_scripts(
        self,
        args: Namespace,
        root_parser: LibArgParser,
        node: ParserConfig,
        target: str,
        config_root: Path | str | None,
        script_dir: str | None,
        chosen: str | None,
        owner: ParserConfig | None,
    ) -> list[tuple[Path | str, str, str]]:
        # order: inherited sigils (their script, their chosen subcommand),
        # then this node's script, then this node's chosen subcommand
        found_scripts = []
        script_dir = node.script_dir or script_dir

        for lib_root, lib in node.inherited:
            found_scripts += self._node_scripts(
                args, root_parser, lib, lib.name, lib_root,
                None,  # never inherit script_dir across sigils
                chosen, owner,
            )

        if node.script:
            if not script_dir:
                _logger.critical(
                    'Failed to resolve script dir for script %s of command %s.',
                    node.script,
                    target,
                )
                sys.exit(ExitCodes.MISSING_SCRIPT.value)
            found_scripts.append((config_root, script_dir, node.script))

        if chosen is not None and node is owner:
            found_scripts += self.get_scripts(
                args, chosen, root_parser, node.subparsers, config_root, script_dir,
            )
        return found_scripts

    def get_scripts(
        self,
        args: Namespace,
        target: str,
        root_parser: LibArgParser,
        data: dict[str, ParserConfig],
        config_root: Path | str | None = None,
        script_dir: str | None = None,
    ) -> list[tuple[Path | str, str, str]]:  # (config_root, dir, script)
        config_root = config_root or self.config_root
        node: ParserConfig = data[target]

        chosen = owner = None
        if self._has_subcommands(node):
            chosen = self._get_next_parser_name(args, target, node)
            if chosen is None:
                # if subcommands exist but no subcommand is used print help instead
                with contextlib.suppress(SystemExit):
                    # we're running our own exit code
                    root_parser.parse_args(sys.argv[1:] + ['--help'])
                sys.exit(ExitCodes.BAD_COMMAND.value)  # nothing to do here
            owner = self._find_owner(node, chosen)

        return self._node_scripts(
            args, root_parser, node, target, config_root, script_dir, chosen, owner
        )

    def _load_scripts(self, script_targets) -> list:
        modules = []
        for root, dir_, script in script_targets:
            try:
                module = self.script_source.import_module(
                    root,
                    dir_,
                    script
                )
                if not module:
                    continue
            except Exception as e:
                # prevent your subcommand from turning your environment
                # into undefined soup by not continuing execution
                _logger.critical(f'failed to load script "{script}"\n  {e}')
                sys.exit(ExitCodes.MISSING_SCRIPT.value)
            if not isinstance(getattr(module, 'run', None), Callable):
                _logger.critical('def run not missing or not callable')
                sys.exit(ExitCodes.MISSING_SCRIPT.value)
            modules.append(module)
        return modules

    def run_scripts(self, script_targets, namespace, context):
        teardown: list[Callable] = []
        exc = None
        for module in self._load_scripts(script_targets):
            try:
                td = module.run(namespace, context)
                if isinstance(td, Callable):
                    teardown.append(td)
            except Exception as e:
                _logger.error(
                    'Exception during running scripts, running teardown instead',
                )
                exc = e
                break
            except (SystemExit, KeyboardInterrupt) as e:
                _logger.error(
                    'exit during running scripts, running teardown instead',
                )
                exc = e
                break
        # run teardown in reverse order
        for fn in teardown[::-1]:
            # if this raises you really did something wrong
            # and i cannot save you anymore
            fn()
        if exc is not None:
            raise exc
