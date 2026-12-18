import argparse
from typing import Any


def run(args: argparse.Namespace, ctx: dict[str, Any]) -> None:
    greeting = f'Hello {args.name}!'
    if args.shout:
        greeting = greeting.upper()
    print(greeting)
    if args.verbose:
        print(f'(greeted {args.name!r}, shout={args.shout})')
