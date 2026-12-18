import argparse
from typing import Any


def run(args: argparse.Namespace, ctx: dict[str, Any]) -> None:
    ctx['steps'].append('release')
    print(' -> '.join(ctx['steps']))
    print(f'{ctx["artifact"]} tagged {args.tag}')
    print(f'unrecognised arguments: {ctx["other_args"]}')
