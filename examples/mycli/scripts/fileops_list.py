import argparse
from pathlib import Path
from typing import Any


def run(args: argparse.Namespace, ctx: dict[str, Any]) -> None:
    for item in sorted(Path(args.directory).iterdir()):
        if args.long:
            print(f'{item.stat().st_size:>10}  {item.name}')
        else:
            print(item.name)
