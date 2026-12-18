import argparse
from typing import Any


def run(args: argparse.Namespace, ctx: dict[str, Any]) -> None:
    ctx['steps'].append('build' + (' (clean)' if args.clean else ''))
    ctx['artifact'] = f'{args.slug}.tar.gz'
