import argparse
from typing import Any


def run(args: argparse.Namespace, ctx: dict[str, Any]) -> None:
    result = args.a + args.b
    print(f'{args.a} + {args.b} = {result}' if args.verbose else result)
