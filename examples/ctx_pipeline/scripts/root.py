import argparse
from typing import Any


def run(args: argparse.Namespace, ctx: dict[str, Any]) -> None:
    args.slug = args.name.lower().replace(' ', '-')  # new attribute for later scripts
    ctx['steps'] = ['root']
