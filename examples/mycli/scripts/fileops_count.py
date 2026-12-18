import argparse
from pathlib import Path
from typing import Any


def run(args: argparse.Namespace, ctx: dict[str, Any]) -> None:
    files = (f for f in Path(args.directory).iterdir() if f.is_file())
    if args.extension:
        files = (f for f in files if f.suffix == args.extension)
    print(f'Count: {sum(1 for _ in files)}')
