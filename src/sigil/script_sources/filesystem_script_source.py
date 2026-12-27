import importlib.util
import logging
import sys
from importlib.abc import Loader
from pathlib import Path
from typing import cast

from sigil.models import SubcommandModule

from .script_source import ScriptSource

_logger = logging.getLogger(__name__)


class FilesystemScriptSource(ScriptSource):
    def _construct_package_name(
        self,
        config_root_path: Path,
        module_dir: Path,
        module_name: str
    ) -> str:
        module_dir_str = str(module_dir)
        if module_dir_str not in sys.path:
            sys.path.insert(0, module_dir_str)

        root_str = str(config_root_path)
        if root_str not in sys.path:
            sys.path.insert(0, root_str)

        try:
            rel_path = module_dir.relative_to(config_root_path)
            # also insert into sys.modules for other imports
            p = module_dir.relative_to(config_root_path.parent)
            pk = '.'.join(p.parts)
            self._insert_fake_init(pk, module_dir)
        except ValueError:
            # If the module is outside config_root, fallback to a safe unique namespace
            rel_path = Path("_dynamic_") / module_dir.name

        package_name = ".".join(rel_path.parts)  # e.g., "subcommands.foo"
        # an inherited sigil may have the same relative dir/name
        # (scripts.root); namespace by sigil root dir so sys.modules doesn't clash
        package_name = f"{config_root_path.name}.{package_name}"
        fully_qualified_name = (
            f"{package_name}.{module_name}"
            if package_name
            else module_name
        )
        return fully_qualified_name

    def import_module(
        self,
        config_root: Path,
        path:str | None,
        module_name: str
    ) -> SubcommandModule | None:
        if path is None:
            _logger.warning(
                f"no root path declared for script loading, skipping {module_name}"
            )
            return None
        config_root_path = Path(config_root).resolve()
        module_dir = (config_root_path/path).resolve()
        file_path = str(module_dir/f'{module_name}.py')

        package_name = self._construct_package_name(
            config_root_path,
            module_dir,
            module_name
        )
        spec = importlib.util.spec_from_file_location(package_name, file_path)
        if not spec:
            raise FileNotFoundError(file_path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[package_name] = module
        cast(Loader, spec.loader).exec_module(module)
        return cast(SubcommandModule, module) # or at least assumed to be by contract

    def _insert_fake_init(self, key, path):
        from types import ModuleType
        m = ModuleType(key)
        m.__file__ = str(path/'__init__.py')
        m.__path__ = [str(path)]
        m.__package__ = key
        sys.modules[key] = m
