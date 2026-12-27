from importlib.metadata import version

__version__ = version('sigil-cli')

from .datasource import (
    DataSource,
    JSONSource,
)

try:
    from .datasource import YmlSource  # noqa: F401

    yml_ok = True
except (ImportError, ModuleNotFoundError):
    yml_ok = False
from .entrypoint import run_from_config
from .models import (
    Argument,
    ArgumentGroup,
    ExitCodes,
    LibArgParser,
    ParserConfig,
    SubcommandModule,
)
from .script_sources import (
    FilesystemScriptSource,
    ScriptSource,
)
from .stages import (
    Builder,
    Parser,
    Registry,
    Resolver,
    ScriptLoader,
)

__all__ = [
    'run_from_config',
    'Argument',
    'ArgumentGroup',
    'ExitCodes',
    'LibArgParser',
    'ParserConfig',
    'SubcommandModule',
    'Parser',
    'Registry',
    'Resolver',
    'Builder',
    'ScriptLoader',
    'DataSource',
    'JSONSource',
    'FilesystemScriptSource',
    'ScriptSource',
]

if yml_ok:
    __all__.append('YmlSource')
