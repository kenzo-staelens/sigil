
import argparse
from pathlib import Path

from sigil import Parser
from sigil.stages import Registry

from .util import get_datasource, registers


def link_registry_item(projectroot, datasource_name='YmlSource'):
    datasource = get_datasource(datasource_name)
    raw = Parser(datasource).load(projectroot)
    resolved_path = Path(projectroot).resolve()
    Registry().write_registry(raw['root'].name, resolved_path)

@registers('link', 'manually add a sigil to the registry.')
def add_sigil_requirements(command: argparse.ArgumentParser):
    command.add_argument(
        'path',
        help="target project, default '.'",
        nargs='?',
        default='.'
    )

    return lambda args: link_registry_item(args.path, args.datasource)
