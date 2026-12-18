import argparse
from typing import Any


def run(args: argparse.Namespace, ctx: dict[str, Any]) -> None:
    fmt = 'json' if args.json else 'csv' if args.csv else 'text'
    print(f'exporting {args.sources} as {fmt} to {args.out}')
    if not args.quiet:
        print(
            f'retries={args.retries} ratio={args.ratio} '
            f'level={args.level} tags={args.tag}'
        )
