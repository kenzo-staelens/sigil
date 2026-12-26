import logging
import sys
from typing import TypeAlias

from sigil.datasource import DataSource
from sigil.models import ExitCodes, LibArgParser, ParserConfig

_logger = logging.getLogger(__name__)

dependencies_type: TypeAlias = dict[str, tuple[ParserConfig, LibArgParser, str]]

class Resolver:
    @classmethod
    def resolve_inheritance(
        cls,
        raw_config: dict[str, ParserConfig],
        dependencies: dependencies_type | None = None
    ) -> ParserConfig:
        # build the tree starting at "root", then attach items until
        # items can no longer be attached
        # note that this dictionary contains *references* to every resolved
        # object, therefore editing an object at the root of this dictionary
        # also edits it at an arbitrary nested point (because thats how references work)
        # in the end we will just return "root"
        resolved: dict[str, ParserConfig] = {}
        changed = True

        if dependencies is None:
            dependencies = {}

        if 'root' not in raw_config:
            _logger.critical('missing root definition, aborting.')
            sys.exit(ExitCodes.MISSING_ROOT.value)

        cls._attach_dependencies(raw_config['root'], dependencies)
        resolved['root'] = raw_config['root']

        while changed:
            changed = False # stays false unless something is attached
            for internal_id, config_item in raw_config.items():
                if cls._attach_config(
                    internal_id,
                    resolved,
                    config_item,
                    dependencies,
                ):
                    changed = True

        # log unattached items:
        for item in (raw_config.keys() - resolved.keys()):
            _logger.warning(f'Command {item} may be orphaned')

        return resolved['root']  # one "root" is required

    @classmethod
    def _attach_dependencies(
        cls,
        config_item: ParserConfig,
        dependencies: dependencies_type
    ):
        # attach live dependencies for builder
        for name in config_item.inherit:
            if name in dependencies:
                dep = dependencies[name]
                # scripts are *not* merged into this config_item;
                # the script loader walks dep's own tree using dep's own root
                config_item.inherited.append((dep[2], dep[0]))
                config_item.parents.append(dep[1])
            else:
                _logger.warning(
                    'inherited parser %s was not found, ignoring.',
                    name
                )

    @classmethod
    def _attach_config(
        cls,
        internal_id: str,
        resolved: dict[str, ParserConfig],
        config_item: ParserConfig,
        dependencies: dependencies_type,
    ) -> bool:
        if internal_id in resolved: # already resolved, "del" is dangerous
            return False

        parent = config_item.parent

        if not parent or parent not in resolved:
            return False

        cls._attach_dependencies(config_item, dependencies)

        # only attach if we can
        changed = True
        if config_item.load:
            # only actually attach if loaded
            # so we can still warn on actual orphans
            # while ignoring intentionally disabled objects
            subparsers = resolved[parent].subparsers
            subparsers[config_item.name]= config_item
            resolved[parent].subparsers = subparsers
        else:
            _logger.info(f"{internal_id} marked as unloaded, ignoring tree")
            # no continue as we still need to register the key
            # such that it's children don't cause warnings
        resolved[internal_id] = config_item
        return changed

    @staticmethod
    def load_dependencies(
        depends: dict[str, type[DataSource] | None],
        default_datasource: DataSource | type[DataSource],
    ) -> dict[str, tuple]:
        # deferred imports: entrypoint/builder/registry import this module
        from sigil.entrypoint import load_from_config
        from sigil.stages.builder import Builder
        from sigil.stages.registry import Registry

        registry = Registry().read_registry()
        for dep in depends:
            if dep not in registry:
                _logger.critical('could not resolve dependency %s', dep)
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
