import argparse

import pytest

from sigil.cli_tools.util import COMMAND_REGISTRY, REGISTER_CALLABLES, get_datasource
from sigil.models import ExitCodes


def test_cli_util(
    capsys: pytest.CaptureFixture
) -> None:
    parser = argparse.ArgumentParser(prog='sigil')
    parser.add_argument('--version', action='version', version='Sigil x.x.x')
    sub = parser.add_subparsers(title="subcommands", dest='command')

    assert len(REGISTER_CALLABLES) == 5
    for fn in REGISTER_CALLABLES:
        fn(sub)

    with pytest.raises(SystemExit):
        # argparse raises on -h :/
        parser.parse_args(['-h'])

    # # Act & Assert: should not raise or exit
    captured = capsys.readouterr().out.strip()
    print('xxx',captured)
    for k in COMMAND_REGISTRY.keys():
        assert k in captured

def test_unknown_datasource_exits_with_code(capsys):
    with pytest.raises(SystemExit) as e:
        get_datasource('NopeSource')
    # sys.exit(Enum) would exit 1 with the enum printed, not its value
    assert e.value.code == ExitCodes.MISSING_DATASOURCE.value
