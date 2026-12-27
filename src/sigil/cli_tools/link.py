import argparse
import logging
import sys
from pathlib import Path

from sigil import Parser
from sigil.models import ExitCodes
from sigil.stages import Registry

from .util import get_datasource, registers

_logger = logging.getLogger(__name__)

def link_registry_item(
    projectroot,
    datasource_name='YmlSource',
    manifest='manifest.yml'
):
    datasource = get_datasource(datasource_name)
    parser = Parser(datasource)
    manifest = parser.get_manifest(projectroot, manifest)
    raw = parser.load(projectroot, manifest)
    resolved_path = Path(projectroot).resolve()
    if not raw.get('root'):
        _logger.critical('Could not determine root command')
        sys.exit(ExitCodes.MISSING_ROOT.value)
    Registry().write_registry(raw['root'].name, resolved_path)

@registers('link', 'manually add a sigil to the registry.')
def add_sigil_link(command: argparse.ArgumentParser):
    command.add_argument(
        'path',
        help="target project, default '.'",
        nargs='?',
        default='.'
    )

    command.add_argument(
        '--manifest',
        help="manifest filename, default 'manifest.yml'",
        default='manifest.yml'
    )

    return lambda args: link_registry_item(args.path, args.datasource, args.manifest)
