from pathlib import Path

import pytest

from sigil.cli_tools.link import link_registry_item
from sigil.cli_tools.unlink import unlink_registry_item
from sigil.models import ExitCodes
from sigil.stages import Registry

EXAMPLES = Path(__file__).parent.parent / 'examples'


def test_unlink_removes_entry(home):
    link_registry_item(str(EXAMPLES / 'helloworld'))
    assert 'helloworld' in Registry().read_registry()

    unlink_registry_item('helloworld')

    assert Registry().read_registry() == {}


def test_unlink_leaves_other_entries(home):
    link_registry_item(str(EXAMPLES / 'helloworld'))
    link_registry_item(str(EXAMPLES / 'greeter'))

    unlink_registry_item('helloworld')

    assert list(Registry().read_registry()) == ['greeter']


def test_unlink_matches_whole_names_only(home, tmp_path):
    for name in ('demo', 'demo2'):
        (tmp_path / name).mkdir()
        Registry().write_registry(name, tmp_path / name)

    unlink_registry_item('demo')

    assert list(Registry().read_registry()) == ['demo2']


def test_unlink_removes_stale_entry(home, tmp_path):
    # the path is gone, read_registry() already hides such entries
    Registry().registry_path.write_text(f'gone:{tmp_path / "nope"}\n')

    unlink_registry_item('gone')

    assert Registry().registry_path.read_text() == ''


def test_unlink_unknown_name_exits(home, capsys):
    link_registry_item(str(EXAMPLES / 'helloworld'))

    with pytest.raises(SystemExit) as e:
        unlink_registry_item('nope')

    assert e.value.code == ExitCodes.FILE_NOT_FOUND.value
    assert "'nope' is not in the registry" in capsys.readouterr().out
    assert 'helloworld' in Registry().read_registry()  # untouched


def test_unlink_does_not_touch_the_sigil_itself(home):
    link_registry_item(str(EXAMPLES / 'helloworld'))

    unlink_registry_item('helloworld')

    assert (EXAMPLES / 'helloworld' / 'manifest.yml').exists()
