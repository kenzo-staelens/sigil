import argparse
import sys

from sigil.models import ExitCodes
from sigil.stages import Registry

from .util import registers


def unlink_registry_item(name):
    if not Registry().remove_registry(name):
        print(f"'{name}' is not in the registry")
        sys.exit(ExitCodes.FILE_NOT_FOUND.value)

@registers('unlink', 'remove a sigil from the registry.')
def add_sigil_unlink(command: argparse.ArgumentParser):
    command.add_argument(
        'name',
        help="root command name of the sigil"
    )

    return lambda args: unlink_registry_item(args.name)
