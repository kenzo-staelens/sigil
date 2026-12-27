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
        script_source: ScriptSource | type[ScriptSource],
        root_parser: LibArgParser,
        args: Namespace
    ):
        if isinstance(script_source, type):
            script_source = script_source()
        self.script_source = script_source
        self.root_parser = root_parser
        self.parser_args = args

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

    def _node_scripts(
        self,
        node: ParserConfig,
        target: str,
        config_root: Path | str | None,
        script_dir: str
    ):
        script_dir = node.script_dir or script_dir
        found_scripts = []
        for lib_root, lib in node.inherited:
            if not lib.script:
                continue
            found_scripts.append((
                lib_root,
                lib.script_dir,
                lib.script
            ))

        if node.script:
            if not script_dir:
                _logger.critical(
                    'Failed to resolve script dir for script %s of command %s.',
                    node.script,
                    target,
                )
                sys.exit(ExitCodes.MISSING_SCRIPT.value)
            found_scripts.append((config_root, script_dir, node.script))
        return found_scripts

    def get_scripts(
        self,
        target: str,
        data: dict[str, ParserConfig],
        config_root: Path | str | None = None,
        script_dir: str | None = None,
    ):
        node: ParserConfig = data[target]

        chosen = None
        if self._has_subcommands(node):
            chosen = getattr(self.parser_args, COMMAND_DEST_FMT % node.dest_name, None)
            if chosen is None:
                # if subcommands exist but no subcommand is used print help instead
                with contextlib.suppress(SystemExit):
                    # we're running our own exit code
                    self.root_parser.parse_args(sys.argv[1:] + ['--help'])
                sys.exit(ExitCodes.BAD_COMMAND.value)  # nothing to do here
        found = self._node_scripts(
            node,
            target,
            config_root,
            script_dir
        )

        next_node_path, next_node = self._get_next_node(node, chosen)
        if next_node:
            found += self.get_scripts(
                chosen,
                next_node.subparsers,
                next_node_path or config_root,
                next_node.script_dir or script_dir
            )
        return found

    def _get_next_node(self, node: ParserConfig, chosen: str):
        if chosen in node.subparsers:
            return None, node
        for lib_root, lib in node.inherited:
            r = self._get_next_node(lib, chosen)
            if r[1] is None:
                # maybe in another subparser
                continue
            if r[0] is None:
                # get next node found in lib.subparsers
                # swap in relevant lib_root
                return lib_root, lib
            # just unrolling recursion
            return r
        return None, None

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
