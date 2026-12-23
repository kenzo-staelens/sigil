import argparse
import contextlib
import logging
import sys
from pathlib import Path

from sigil import Builder, Parser, Registry, Resolver
from sigil.models import ExitCodes

from .util import get_datasource, registers


# small helper to capture logs from in the guts of sigil
class WarningCollector(logging.Handler):
    """A handler that stores all records at WARNING level or above."""
    def __init__(self):
        super().__init__()
        self.messages = []

    def emit(self, record):
        # Only store messages (you could also filter by level here)
        if record.levelno >= logging.INFO:
            self.messages.append(record)

@contextlib.contextmanager
def capture_package_warnings(package_name):
    """
    Captures INFO-level (and higher) logs from the given package tree.
    Example: capture_package_warnings('myproject')
    Info doesn't cause nonzero exit

    Note that default loglevel is Info and is therefore not displayed by default
    """
    collector = WarningCollector()
    # Get the package root logger – children will propagate to it
    package_logger = logging.getLogger(package_name)
    package_logger.addHandler(collector)
    try:
        yield collector
    finally:
        package_logger.removeHandler(collector)

# might as well use a logger and have cleaner counting logic
_logger = logging.getLogger(__name__)


def _effective_script_dir(raw, c_id):
    # closest script_dir on the command or its ancestors, like ScriptLoader does
    seen = set()
    while c_id in raw and c_id not in seen:
        seen.add(c_id)
        if raw[c_id].script_dir:
            return raw[c_id].script_dir
        c_id = raw[c_id].parent
    # orphans are reported elsewhere, don't also report their scripts as unfindable
    return raw['root'].script_dir


def _load_dependencies(datasource, manifest):
    # dependencies (see `depends`) must be resolved or inherited commands are
    # silently dropped from the tree
    depends = Parser(datasource).get_dependencies(manifest)
    if not depends:
        return {}
    registry = Registry().read_registry()
    missing = [dep for dep in depends if dep not in registry]
    for dep in missing:
        _logger.error(
            f'could not resolve dependency {dep}, is it in the registry? '
            '(see `sigil link`)'
        )
    if missing:
        sys.exit(ExitCodes.MISSING_DEPENDENCY.value)
    return Resolver.load_dependencies(depends, datasource)


def _check_script_dirs(raw, projectpath):
    # script_dir may be set on any command, children follow their closest ancestor
    for c_id, command_def in raw.items():
        if not command_def.script_dir:
            continue
        if (projectpath/command_def.script_dir).is_dir():
            continue
        if c_id == 'root':
            _logger.warning('script_dir may be missing or unreachable')
        else:
            _logger.warning(
                f'script_dir "{command_def.script_dir}" of command "{c_id}" '
                'may be missing or unreachable'
            )


def _check_commands(raw, projectpath):
    for c_id, command_def in raw.items():
        if not command_def.help and c_id != 'root':
            _logger.warning(f'command {c_id} may be missing help text')
        if not command_def.script:
            continue
        script_dir = _effective_script_dir(raw, c_id)
        if not script_dir:
            _logger.warning(f'script defined on "{c_id}" but no script dir defined')
        elif (
            (projectpath/script_dir).is_dir()  # a missing dir is already warned about
            and not (projectpath/script_dir/f'{command_def.script}.py').exists()
        ):
            _logger.warning(
                f'script "{command_def.script}" defined on '
                f'command "{c_id}" not found'
            )


# actual validation logging
def _validate_project(
    projectroot,
    datasource_name='YmlSource',
    manifest_filename='manifest.yml'
):
    projectpath = Path(projectroot)

    if not (projectpath/manifest_filename).exists():
        _logger.error('missing manifest, aborting.')
        # we don't actually need to exit because
        # this tool catches systemexit
        # but better to be consistent anyway
        sys.exit(ExitCodes.MISSING_MANIFEST.value)

    datasource = get_datasource(datasource_name)
    parser = Parser(datasource)
    manifest = parser.get_manifest(projectroot, manifest_filename)
    raw = parser.load(projectroot, manifest)

    # these are easier for us to check
    if 'root' not in raw:
        _logger.error('missing required root command')
        sys.exit(ExitCodes.MISSING_ROOT.value)

    dependency_parsers = _load_dependencies(datasource, manifest)
    # alerts basic structural errors for us
    resolved = Resolver.resolve_inheritance(raw, dependency_parsers)
    Builder.build(resolved)  # catches the case for "only one default subcommand"

    _check_script_dirs(raw, projectpath)
    _check_commands(raw, projectpath)

# exit code wrapper
# validation partially happens deep in the guts of sigil,
# this caputures all validation logs, counts and converts to exit code
def validate_project(
    projectroot,
    datasource_name='YmlSource',
    manifest_filename='manifest.yml'
):
    package_name = __name__.split('.', 1)[0]
    with capture_package_warnings(package_name) as collector:
        try:
            _validate_project(
                projectroot,
                datasource_name,
                manifest_filename
            )
        except SystemExit:  # special case to not hard exit
            pass

    errors = [r for r in collector.messages if r.levelno >= logging.ERROR]
    warnings = [r for r in collector.messages if r.levelno == logging.WARNING]

    for rec in collector.messages:
        print(f"{rec.levelname}: {rec.getMessage()}", file=sys.stderr)

    error_count = len(errors)
    warning_count = len(warnings)

    if error_count > 0:
        print(
            f'Validation failed with {error_count} error(s) '
            f'and {warning_count} warning(s).',
            file=sys.stderr
        )
        sys.exit(2)
    elif warning_count > 0:
        print(
            f"Validation had {warning_count} warning(s) (no errors).",
            file=sys.stderr
        )
        sys.exit(1)
    else:
        print("Validation passed successfully.", file=sys.stderr)


@registers('validate', 'validate structure of a sigil')
def add_sigil_validate(command: argparse.ArgumentParser):
    command.add_argument(
        'path',
        help="project to validate, default '.'",
        nargs='?',
        default='.',
    )
    command.add_argument(
        '--manifest',
        help="manifest filename, default 'manifest.yml'",
        default='manifest.yml'
    )
    return lambda args: validate_project(args.path, args.datasource, args.manifest)
