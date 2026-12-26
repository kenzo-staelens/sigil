from sigil.models import Argument, ArgumentGroup, LibArgParser, ParserConfig

try:
    import argcomplete  # type: ignore
    USE_ARGCOMPLETE = True
except Exception:
    USE_ARGCOMPLETE=False
import logging
from typing import Any

COMMAND_DEST_FMT='_sigil_internal_%s'
META_NAME_FIELD = '_sigil_meta_name'
_logger = logging.getLogger(__name__)

class Builder:
    # also in place modification, returning just causes more problems anyway
    @classmethod
    def _build_subparsers(
        cls,
        base_parser: LibArgParser,
        parser_data: ParserConfig
    ) -> None:
        # own subcommands + those of inherited sigils, one action
        subcommands = cls._collect_subcommands(parser_data)
        if subcommands:
            argparse_group = base_parser.add_subparsers(
                dest=COMMAND_DEST_FMT % parser_data.dest_name,
                title='subcommands',
            )
            last_default = None  # find the last default
            for _, subcommand in subcommands.items():
                try:
                    argparser = argparse_group.add_parser(
                        subcommand.name,
                        parents=subcommand.parents,
                        help=subcommand.help,
                        **subcommand.parser_kwargs,
                    )
                    setattr(argparser, META_NAME_FIELD, subcommand.dest_name)
                    if hasattr(base_parser, META_NAME_FIELD):
                        argparser.set_defaults(**{
                            COMMAND_DEST_FMT % getattr(base_parser, META_NAME_FIELD):
                            subcommand.name
                        })
                except Exception as e:
                    _logger.error(
                        f"unable to instantiate subcommand '{subcommand.name}'\n  {e}"
                    )
                    continue  # parser cannot be resqued
                for arg in subcommand.args:
                    try:
                        cls.attach_argument(argparser, arg)
                    except Exception as e:
                        _logger.error(
                            f"unable to attach argument {getattr(arg,'name', '?')} "
                            f"to command '{getattr(subcommand, 'name', '?')}'\n  {e}"
                        )
                        # parser valid, just some args missing
                if subcommand.default:
                    if last_default:
                        _logger.warning(
                            f'last default {last_default} overridden '
                            f'with {subcommand.name}'
                        )
                    last_default = subcommand.name
                # always recurse, inherited subcommands count too
                cls._build_subparsers(argparser, subcommand)
            if last_default:
                base_parser.set_default_subparser(last_default)

    @classmethod
    def _collect_subcommands(cls, parser_data: ParserConfig) -> dict[str, ParserConfig]:
        # own subcommands first, then those of inherited sigils (recursively).
        # on a name clash the first one wins, ScriptLoader._find_owner mirrors this
        merged = dict(parser_data.subparsers)
        for _, lib in parser_data.inherited:
            for name, sub in cls._collect_subcommands(lib).items():
                if name in merged:
                    _logger.warning(
                        f"inherited subcommand '{name}' clashes with an existing "
                        f"subcommand of '{parser_data.name}', ignoring"
                    )
                else:
                    merged[name] = sub
        return merged

    @classmethod
    def build_parent(cls, root_data: ParserConfig) -> LibArgParser:
        # arguments only: this is what gets passed as argparse `parents`.
        # subcommands are merged into the inheriting command by
        # _build_subparsers, copying the subparsers action through `parents`
        # would shadow the inheriting command's own subcommands
        parent = LibArgParser(
            root_data.name,
            parents=root_data.parents,
            **root_data.parser_kwargs,
        )
        for arg in root_data.args or []:
            cls.attach_argument(parent, arg)
        return parent

    @classmethod
    def attach_argument(
        cls,
        parser: LibArgParser,
        argument_config: Argument | ArgumentGroup
    ) -> None:
        if isinstance(argument_config, ArgumentGroup):
            cls.attach_argumentgroup(parser, argument_config)
            return

        conditional_args: dict[str, Any] = {}
        # fix edge cases for actions that do not take required
        skip_req = argument_config.kw.get('action') in {'version', 'help'}
        if not skip_req and any(x.startswith('-') for x in argument_config.name):
            # if no '--name' or '-n' exists it's required by default
            conditional_args['required']=argument_config.required

        parser.add_argument(
            *argument_config.name,
            help=argument_config.help,
            **(argument_config.kw | conditional_args)
        )

    @classmethod
    def attach_argumentgroup(
        cls,
        parser: LibArgParser,
        argument_config: ArgumentGroup
    ):
        if argument_config.mutex:
            group_method = parser.add_mutually_exclusive_group
        else:
            group_method = parser.add_argument_group
        grp = group_method(**argument_config.kw)
        for arg in argument_config.args:
            # for all intents and purposes in attach_argument(group)
            # a group has the same interface used in these methods
            # as a parser has; we can thus assume group is a parser
            cls.attach_argument(grp, arg) # type: ignore

    @classmethod
    def build(
        cls,
        root_data: ParserConfig
    ) -> LibArgParser:
        root_parser = LibArgParser(
            root_data.name,
            parents=root_data.parents,
            **root_data.parser_kwargs,
        )
        for arg in root_data.args or []:
            try:
                cls.attach_argument(root_parser, arg)
            except Exception as e:
                _logger.error(
                    f"unable to attach argument {getattr(arg,'name', '?')} "
                    f"to command 'root'\n  {e}"
                )

        setattr(root_parser, META_NAME_FIELD, root_data.name)
        cls._build_subparsers(root_parser, root_data)
        if USE_ARGCOMPLETE:
            argcomplete.autocomplete(root_parser)  # type: ignore

        return root_parser
