from enum import Enum, auto


class ExitCodes(Enum):
    FILE_NOT_FOUND = 1  # generic not found
    MISSING_DATASOURCE = auto()  # could not even begin parsing
    MISSING_MANIFEST = auto()
    BAD_MANIFEST = auto()  # generic could not parse
    MISSING_ROOT = auto()
    MISSING_DEPENDENCY = auto()
    NAME_EXISTS = auto()
    BAD_COMMAND = auto()
    MISSING_SCRIPT = auto()
