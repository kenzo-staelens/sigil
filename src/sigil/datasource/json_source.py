import itertools
import json
import logging
import sys
import warnings
from pathlib import Path

from sigil.models import ExitCodes

from .datasource import DataSource
from .helper import expandpath

_logger = logging.getLogger(__name__)


# base defines abstract as not-classmethod
# though instantiation is not a requirement
# if you don't need instance data, classmethods are fine too
# NOTE: intentionally not a shared superclass with YmlSource
class JSONSource(DataSource):
    def read(self, root_path: Path, filename: str) -> dict:
        try:
            target = root_path/filename
            with open(target) as f:
                return json.load(f)
        except FileNotFoundError:
            _logger.error(f"file '{target}' not found")
            sys.exit(ExitCodes.FILE_NOT_FOUND.value)
        except json.JSONDecodeError as e:
            _logger.error(f"malformed json file ({target})\n  {e}")
            sys.exit(ExitCodes.BAD_MANIFEST.value)


    def read_manifest(self, root_path: Path, filename: str) -> list | None:
        # indirection? yes
        # can new datasources implement a better manifest vs data? also yes
        raw_manifest = self.read(root_path, filename)
        if isinstance(raw_manifest, list):
            warnings.warn(
               "Legacy-style manifests are deprecated since 1.6.0 "
               "and will be removed in a future release.",
               FutureWarning,
               stacklevel=2,
            )
            raw_manifest = {'include': raw_manifest}
        res_manifest = []
        for line in raw_manifest.get('include', []):
            res_manifest = itertools.chain(
                res_manifest,
                expandpath(root_path, Path(line))
            )
        return res_manifest


    def read_configuration(self, root_path: Path, filename: str) -> dict | None:
        return self.read(root_path, filename)

