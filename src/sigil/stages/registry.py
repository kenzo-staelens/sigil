# Registry is used to find sigils for "depends"
import os
from logging import Logger
from pathlib import Path

logger = Logger(__name__)


class Registry:
    def __init__(self):
        default_registry = Path.home() / '.sigil' / 'registry'
        self.registry_path = default_registry
        if p := os.getenv('SIGIL_REGISTRY_PATH'):
            try:
                self.registry_path = Path(p).expanduser()
                if not self._init_registry():
                    self.registry_path = default_registry
            except Exception:
                logger.warning(
                    f'could not resolve path {p}, falling back to {self.registry_path}',
                )
        if not self.registry_path.exists():
            self._init_registry()

    def _init_registry(self):
        try:
            self.registry_path.parent.mkdir(parents=True, exist_ok=True)
            self.registry_path.touch()
            return True
        except Exception:
            logger.warning(
                f'could not create file {self.registry_path}',
            )
        return False

    def read_registry(self) -> dict[str, str]:
        registry = {}
        if not os.access(self.registry_path, os.R_OK):
            logger.error('Could not open registry for reading, returning empty.')
            return registry
        with open(self.registry_path) as f:
            for line in f.readlines():
                if not line.strip():
                    continue
                data = line.strip().split(':', maxsplit=1)
                if len(data) != 2:
                    logger.warning('Malformed registry entry: %s', line)
                    continue
                # should not test on path is an existing file path
                # if future datasources are non-local-file
                # (which is technically supported)
                k, v = data
                registry[k] = v
        return registry

    def write_registry(self, name: str, path: Path | str):
        if not os.access(self.registry_path, os.W_OK):
            logger.error('Could not open registry for writing, skipping.')

        registry = self.read_registry()
        if name in registry:
            if str(path) != registry[name]:
                logger.warning('registry key %s exists: %s\nskipping', name, path)
            return
        with open(self.registry_path, 'a+') as f:
            f.write(f'{name}:{path}\n')
            logger.info('added %s:%s to registry', name, path)

    def remove_registry(self, name: str) -> bool:
        if not os.access(self.registry_path, os.W_OK):
            logger.error('Could not open registry for writing, skipping.')
            return False
        lines = self.registry_path.read_text().splitlines()
        kept = [line for line in lines if line.split(':', maxsplit=1)[0] != name]
        self.registry_path.write_text(''.join(f'{line}\n' for line in kept))
        return len(kept) != len(lines)
