import sys
from logging import Logger
from pathlib import Path
from typing import Any

from .datasource import DataSource, JSONSource
from .models import ExitCodes, LibArgParser, ParserConfig
from .script_sources import FilesystemScriptSource, ScriptSource
from .stages import Builder, Parser, Registry, Resolver, ScriptLoader

DEFAULT_SOURCE = JSONSource

try:
    from .datasource import YmlSource
    DEFAULT_SOURCE = YmlSource
except (ImportError, ModuleNotFoundError):
    pass


logger = Logger(__name__)

# default to yamlloader, use whatever datastore you feel like
def run_from_config(
        config_root: str | Path,
        datasource: DataSource | type[DataSource] = (
            # default to ymlsource if can import
            DEFAULT_SOURCE
        ),
        manifest_target='manifest.yml',
        script_source: ScriptSource=FilesystemScriptSource  # also default to FS scripts
    ) -> None:
    resolved, parser = load_from_config(config_root, datasource, manifest_target)
    execution_context = {}

    if resolved.known_args:
        args, other_args = parser.parse_known_args()
        execution_context: dict[str, Any] = {'other_args': other_args}
    else:
        args = parser.parse_args()


    scriptloader = ScriptLoader(config_root, script_source)
    scripts = scriptloader.get_scripts(args, 'root', parser, {'root': resolved})
    scriptloader.run_scripts(scripts, args, execution_context)

def load_from_config(
    config_root: str | Path,
    datasource: DataSource | type[DataSource] = (
        # default to ymlsource if can import
        DEFAULT_SOURCE
    ),
    manifest_target='manifest.yml',
) -> tuple[ParserConfig, LibArgParser]:
    parser = Parser(datasource)
    raw_data = parser.load(config_root, manifest_target)
    Registry().write_registry(raw_data['root'].name,config_root)
    depends = parser.get_dependencies(config_root, manifest_target)
    # NOTE: dependency parsers are *not* cached during a run
    dependency_parsers = _handle_dependencies(depends, datasource)
    resolved = Resolver.resolve_inheritance(raw_data, dependency_parsers)
    # parser beyond here is an argparser
    parser = Builder.build(resolved)
    return resolved, parser

def _handle_dependencies(
        depends: dict[str, type[DataSource] | None],
        default_datasource: DataSource | type[DataSource],
    ) -> dict[str, LibArgParser]:
    registry = Registry().read_registry()
    for dep in depends:
        if dep not in registry:
            logger.critical('could not resolve dependency %s', dep)
            sys.exit(ExitCodes.MISSING_DEPENDENCY.value)
    dependency_parsers = {}
    for dep, dep_datasource in depends.items():
        datasource = dep_datasource or default_datasource
        # args-only parser as argparse parent (see Builder.build_parent)
        resolved, _ = load_from_config(registry[dep], datasource)
        dependency_parsers[dep] = (
            resolved, Builder.build_parent(resolved), registry[dep]
        )
    return dependency_parsers
