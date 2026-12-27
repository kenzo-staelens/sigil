import itertools
import json
import logging
import sys
from pathlib import Path
from typing import Any

from sigil.models import ExitCodes

from .datasource import DataSource
from .helper import expandpath

_logger = logging.getLogger(__name__)


# base defines abstract as not-classmethod
# though instantiation is not a requirement
# if you don't need instance data, classmethods are fine too
# NOTE: intentionally not a shared superclass with YmlSource
class JSONSource(DataSource):
    def read(self, root_path: Path | str, filename: str) -> Any:
        if isinstance(root_path, str):
            root_path = Path(root_path)
        target = root_path / filename
        try:
            with open(target) as f:
                return json.load(f)
        except FileNotFoundError:
            _logger.error(f"file '{target}' not found")
            sys.exit(ExitCodes.FILE_NOT_FOUND.value)
        except json.JSONDecodeError as e:
            _logger.error(f'malformed json file ({target})\n  {e}')
            sys.exit(ExitCodes.BAD_MANIFEST.value)
        except PermissionError:
            _logger.error(f'Permissionerror while opening {target}')
            sys.exit(ExitCodes.FILE_NOT_FOUND.value)

    def read_configuration(self, root_path: Path | str, target: str) -> dict | None:
        try:
            return self.read(root_path, target)
        except SystemExit:
            # sys.exit returns a SystemExit
            # indicates already known exception
            return None
        except Exception as e:
            # any exception indicates likely malformed for other reasons
            _logger.error(f'failed to load file [{str(root_path)}]{target}\n  {e}')
            return None

    def read_includes(self, root_path: Path | str, manifest: dict) -> list:
        if isinstance(root_path, str):
            root_path = Path(root_path)
        res_manifest = []
        # prevent key: none from crashing
        for line in manifest.get('include') or []:
            res_manifest = itertools.chain(
                res_manifest,
                expandpath(
                    root_path,
                    Path(line),
                ),
            )
        return list(res_manifest)
