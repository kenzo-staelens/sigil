import argparse
from pathlib import Path
from typing import Any


def run(args: argparse.Namespace, ctx: dict[str, Any]) -> None:
    # runs BEFORE the list/count subcommand scripts: a good place for shared checks
    directory = Path(args.directory)
    if not directory.is_dir():
        raise SystemExit(f'{directory} is not a directory')  # exit code 1
    print(f'Operating on: {directory}')
