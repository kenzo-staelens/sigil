import argparse
from pathlib import Path
from typing import Any


def run(args: argparse.Namespace, ctx: dict[str, Any]) -> None:
    # prints which directory this script was loaded from
    print(f'{Path(__file__).parent.name}/{Path(__file__).stem}')
