# Registry is used to find sigils for "depends"
from logging import Logger
from pathlib import Path

logger = Logger(__name__)

class Registry:
    def __init__(self):
        self.registry_path = Path.home() / '.sigil' / 'registry'
        if not self.registry_path.exists():
            self._init_registry()

    def _init_registry(self):
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)
        self.registry_path.touch()

    def read_registry(self) -> dict[str, str]:
        registry = {}
        with open(self.registry_path) as f:
            for line in f.readlines():
                if not line.strip():
                    continue
                data = line.strip().split(':', maxsplit=1)
                if len(data) != 2:
                    logger.warning('Malformed registry entry: %s', line)
                    continue
                k,v = data
                if not Path(v).exists():
                    logger.warning('Unknown or malformed sigil path: %s', line)
                    continue
                registry[k] = v
        return registry

    def write_registry(self, name: str, path: Path | str):
        registry = self.read_registry()
        if name in registry:
            if str(path) != registry[name]:
                logger.warning('registry key %s exists: %s\nskipping', name, path)
            return
        with open(self.registry_path, 'a+') as f:
            f.write(f'{name}:{path}\n')
            logger.info('added %s:%s to registry', name, path)

    def remove_registry(self, name: str) -> bool:
        lines = self.registry_path.read_text().splitlines()
        kept = [line for line in lines if line.split(':', maxsplit=1)[0] != name]
        self.registry_path.write_text(''.join(f'{line}\n' for line in kept))
        return len(kept) != len(lines)
