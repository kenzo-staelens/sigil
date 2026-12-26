import logging
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from sigil.datasource import REAL_SOURCES, DataSource
from sigil.models import Argument, ExitCodes, ParserConfig

_logger = logging.getLogger(__name__)

# This class converts raw data to dataclasses
# it takes a datasource class to interface with any desired IO
class Parser:
    def __init__(self, datasource: DataSource | type[DataSource]): # type: ignore
        # NOTE: allows accepting datasource classes
        # but leaves option open for user-instantiated objects
        if isinstance(datasource, type):
            datasource: DataSource = datasource()
        self.datasource = datasource

    @classmethod
    def handle_duplicates(
        cls,
        loaded_entry: dict[str, Any],
        loaded_config: dict[str, Any],
        manifest_entry: str
    ) ->  dict[str, Any]:
        """Handle duplicate yaml keys across multiple files.

        :param loaded_entry: currently handled manifest entry
        :type loaded_entry: dict[str, Any]
        :param loaded_config: already loaded configurations
        :type loaded_config: dict[str, Any]
        :param manifest_entry: target entry as defined in manifest.yml
        :type manifest_entry: str
        :return: merged config
        :rtype:  dict[str, Any]
        """
        # note: currently this is the warning only, there's a | elsewhere
        if duplicates := (loaded_entry.keys() & loaded_config.keys()):
            for duplicate in duplicates:
                _logger.warning(
                    f"{manifest_entry} [{duplicate}] already defined, ignoring"
                )
        valid_entries = loaded_entry | loaded_config
        return valid_entries

    @classmethod
    def handle_name_collisions(
        cls,
        loaded_config: dict[str, Any],
        manifest_entry: str
    ) -> dict[str, Any] :
        """Handle name collision where two sibling commands have
        the same argparse name parameter.

        :param loaded_config: deduplicated (by key) configurations
        :type loaded_config: dict[str, Any]
        :param manifest_entry: target entry as defined in manifest.yml
        :type manifest_entry: str
        :return: validated config
        :rtype: dict[str, Any]
        """
        loaded_command_names_config = set()
        valid_entries = {}
        replacable = set()
        for key, item in loaded_config.items():
            identifier = (item.get('parent', None), item.get('name', None))
            if identifier in loaded_command_names_config:
                if identifier in replacable:
                    # hate how i have to next like this
                    if item.get('load', True):
                        valid_entries[key] = item
                        replacable.remove(identifier)
                    continue
                _logger.warning(
                    f"{manifest_entry} [{key}] found duplicated command "
                    f"[{item.get('name')}] in parent command "
                    f"[{item.get('parent', None)}], ignoring"
                )
            else:
                if not item.get('load', True):
                    replacable.add(identifier)
                valid_entries[key] = item
            loaded_command_names_config.add(
                (item.get('parent', None), item.get('name', None))
            )
        return valid_entries

    def get_dependencies(
        self,
        manifest: dict
    ) -> dict[str, type[DataSource] | None]:
        depends = manifest.get('depends', []) or []
        if not isinstance(depends, list):
            _logger.critical("could not parse dependencies, ignoring")
            depends = []
        dependencies = {}
        for item in depends:
            if isinstance(item, str):
                dependencies[item] = None
            elif isinstance(item, dict):
                dependencies[item['name']] = self.get_datasource(item['datasource'])
        return dependencies

    @property
    def _validation_predicates(self) -> list[tuple[
        Callable[[Any], bool],
        str,
        ExitCodes]
    ]:
        return [
            (
                lambda manifest: isinstance(manifest, dict),
                "could not parse manifest",
                ExitCodes.BAD_MANIFEST
            ),
            (
                lambda manifest: isinstance(manifest.get('include') or [], list),
                "include list not a list",
                ExitCodes.BAD_MANIFEST
            ),
            (
                lambda manifest: all(
                    isinstance(x,str)
                    for x in (manifest.get('include') or [])
                ),
                "non-string include detected",
                ExitCodes.BAD_MANIFEST
            ),
            (
                lambda manifest: isinstance(manifest.get('depends') or [], list),
                "dependency list not a list",
                ExitCodes.BAD_MANIFEST
            ),
            (
                lambda manifest: all(
                    isinstance(x,str)
                    or (isinstance(x, dict) and 'name' in x and 'datasource' in x)
                    for x in (manifest.get('depends') or [])
                ),
                "invalid dependency detected",
                ExitCodes.BAD_MANIFEST
            ),
        ]


    def _validate_manifest(self, manifest):
        for predicate, msg, exitcode in self._validation_predicates:
            if not predicate(manifest):
                _logger.error(msg)
                sys.exit(exitcode.value)

    def get_manifest(
        self,
        config_root: Path | str,
        manifest_file: str = 'manifest.yml'
    ):
        manifest = self.datasource.read_manifest(config_root, manifest_file)
        if not manifest:
            _logger.critical("could not load manifest, aborting")
            sys.exit(ExitCodes.MISSING_MANIFEST.value)
        return manifest

    def _load_entry(self, loaded_entry: dict, entry, unload_marks: set):
        tmp = {}
        for k, v in loaded_entry.items():
            if not isinstance(v, dict):
                _logger.warning(f"could not parse {entry}.{k}")
                continue
            if not v.get('load', True):
                _logger.info(f'{k} marked as unloaded')
                # truncate extra data
                # the key will later be used for differentiating
                # orphaned children vs intentionally unloaded subtrees
                if k in tmp:
                    continue
                tmp[k] = ParserConfig.construct_unloaded_data(v)
                unload_marks.add(k)
                continue
            if k in tmp:
                unload_marks.remove(k)
            tmp[k] = v  # pesky can't del in for loop :/
        return tmp

    def _convert_to_config(
        self,
        loaded_config: dict[str, Any]
    ) -> dict[str, ParserConfig]:
        for k, v in loaded_config.items():
            try:
                loaded_config[k] = ParserConfig.factory(**v)
            except Exception as e:
                _logger.error(f"failed to parse config '{k}', ignoring\n  {e}")
        # pesky "dictionary changed size during iteration"
        converted_config = {
            k: v
            for k,v in loaded_config.items()
            if isinstance(v, ParserConfig)
        }
        return converted_config

    def load(self, config_root: Path | str, manifest: Any) -> dict[str, ParserConfig]:
        if not manifest:
            _logger.critical("could not load manifest, aborting")
            sys.exit(ExitCodes.MISSING_MANIFEST.value)
        self._validate_manifest(manifest)
        includes = self.datasource.read_includes(config_root, manifest)
        loaded_config = {}
        unload_marks = set()
        for entry in includes:
            loaded_entry = self.datasource.read_configuration(config_root, entry)
            if not isinstance(loaded_entry, dict):
                _logger.warning(f"malformed include {entry}")
                continue
            if not loaded_entry:
                continue
            loaded_entry = self._load_entry(loaded_entry, entry, unload_marks)
            self.convert_args(loaded_entry)
            # remove duplicates by key
            loaded_config = self.handle_duplicates(loaded_entry, loaded_config, entry)
            # remove sibling duplicates by parent
            loaded_config = self.handle_name_collisions(loaded_config, entry)

        return self._convert_to_config(loaded_config)

    @classmethod
    def convert_args(
        cls,
        loaded_entry: dict[str, dict[str, Any]],
    ):
        # while yes default factory; this fixes the edge case where the key is defined
        # but without values
        for command_def in loaded_entry.values():
            args = command_def.get('args') or []
            if not isinstance(args, list):
                args = [args]
            build_args = []
            for arg in args:
                try:
                    build_args.append(Argument.factory(**arg))
                except Exception: # any failure is skipped
                    _logger.error(f'invalid argument definition,\n{arg}\nskipping')
            command_def['args'] = build_args

    def get_datasource(self, name: str) -> type[DataSource] | None:
        if name not in REAL_SOURCES:
            # if you somehow manage to get here
            print(f'could not determine datasource {name}')
            sys.exit(ExitCodes.MISSING_DATASOURCE.value)
        return REAL_SOURCES.get(name)
