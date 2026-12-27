import argparse
from collections.abc import Callable
from typing import Any


# example script
def run(args: argparse.Namespace, ctx: dict[str, Any]) -> Callable[[], Any] | None:
    return
