from .datasource import REAL_SOURCES, DataSource
from .json_source import JSONSource

__all__ = [
    'DataSource',
    'JSONSource',
    'REAL_SOURCES',
]

try:
    # preparation for PEP 771 or conversion to `pip install sigil-cli[yaml]` install
    # any datasources with dependencies should import like this
    from .yml_source import YmlSource  # noqa: F401

    __all__.append('YmlSource')
except (ImportError, ModuleNotFoundError):
    pass
