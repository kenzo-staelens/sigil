from logging import Logger
from pathlib import Path
from typing import Any

from .datasource import DataSource, JSONSource
from .models import LibArgParser, ParserConfig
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
        # also default to FS scripts
        script_source: type[ScriptSource]=FilesystemScriptSource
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
    manifest_data = parser.get_manifest(config_root, manifest_target)
    raw_data = parser.load(config_root, manifest_data)
    depends = parser.get_dependencies(manifest_data)
    # NOTE: dependency parsers are *not* cached during a run
    dependency_parsers = Resolver.load_dependencies(depends, datasource)
    resolved = Resolver.resolve_inheritance(raw_data, dependency_parsers)
    Registry().write_registry(raw_data['root'].name,config_root)
    # parser beyond here is an argparser
    parser = Builder.build(resolved)
    return resolved, parser
