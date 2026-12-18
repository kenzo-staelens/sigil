import argparse
from typing import Any


# example script
def run(args: argparse.Namespace, ctx: dict[str, Any]) -> None:
    print('hello from sub a')
