import argparse
import hashlib
from typing import Any


def run(args: argparse.Namespace, ctx: dict[str, Any]) -> None:
    # --verbose comes from inherit_lib
    digest = hashlib.sha256(args.text.encode()).hexdigest()
    print(f'[inherit_app] hash {digest[:12] if not args.verbose else digest}')
