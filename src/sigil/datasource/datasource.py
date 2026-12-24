import logging
import warnings
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

_logger = logging.getLogger(__name__)

REAL_SOURCES: 'dict[str, type[DataSource]]' = {}

# currently network based datasources are not planned
# but if you do *need* one for some reason, feel free to make a PR
class DataSource(ABC):
    @abstractmethod
    def read(self, root_path: Path | str, filename: str) -> dict:
        ...

    def read_manifest(self, root_path: Path | str, target: str) -> dict:
        manifest = self.read(root_path, target)
        if isinstance(manifest, list):
            warnings.warn(
               "Legacy-style manifests are deprecated since 1.6.0 "
               "and will be removed in a future release.",
               FutureWarning,
               stacklevel=2,
            )
            manifest = {'include': manifest}
        # or at least assumed a dict;
        return manifest

    @abstractmethod
    def read_configuration(self, root_path: Path | str, target: Any) -> dict | None:
        # raw data roughly mapping to internal models
        # validation happens elsewhere
        # datasources shouldn't need to validate
        # for duplicates or malformed data
        ...

    @abstractmethod
    def read_includes(self, root_path: Path | str, manifest: dict) -> list: ...


    def __init_subclass__(cls) -> None:
        import inspect
        clsname = cls.__name__
        if clsname in REAL_SOURCES:
            _logger.warning(
                f'refusing to override already registered datasource class {clsname}',
            )
        if not inspect.isabstract(cls):
            REAL_SOURCES[clsname] = cls
