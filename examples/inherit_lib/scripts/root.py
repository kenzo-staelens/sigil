import argparse
from typing import Any


def run(args: argparse.Namespace, ctx: dict[str, Any]) -> None:
    print(f'[inherit_lib] root (config={args.config})')
