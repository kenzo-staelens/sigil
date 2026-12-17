import argparse
from typing import Any


def run(args: argparse.Namespace, ctx: dict[str, Any]) -> None:
    # --verbose and --config come from inherit_lib
    print(f'Hello {args.name}! config={args.config}')
    if args.verbose:
        print('verbose mode on')
