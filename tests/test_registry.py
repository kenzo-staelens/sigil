from pathlib import Path

import pytest

from sigil.cli_tools.link import link_registry_item
from sigil.models import ExitCodes
from sigil.stages import Registry

EXAMPLE = Path(__file__).parent.parent / 'examples' / 'helloworld'


def test_registry_created_on_init(home):
    reg = Registry()
    assert reg.registry_path == home / '.sigil' / 'registry'
    assert reg.registry_path.exists()
    assert reg.read_registry() == {}


def test_write_and_read_roundtrip(tmp_path):
    target = tmp_path / 'proj'
    target.mkdir()
    Registry().write_registry('proj', target)
    assert Registry().read_registry() == {'proj': str(target)}


def test_write_existing_name_is_not_overwritten(tmp_path):
    a, b = tmp_path / 'a', tmp_path / 'b'
    a.mkdir()
    b.mkdir()
    reg = Registry()
    reg.write_registry('x', a)
    reg.write_registry('x', b)  # conflicting path: skipped
    reg.write_registry('x', a)  # same path: no duplicate
    assert reg.registry_path.read_text().count('x:') == 1
    assert reg.read_registry() == {'x': str(a)}


def test_read_skips_blank_and_malformed(tmp_path):
    good = tmp_path / 'good'
    good.mkdir()
    reg = Registry()
    reg.registry_path.write_text(
        f'\ngood:{good}\nno_colon\na:b:c\nmalformed/some/path'
    )
    assert reg.read_registry() == {
        'good': str(good),
        # drops no_colon as missing
        'a': 'b:c'
        # drops malformed as missing colon but with data
    }


def test_link_registers_project():
    link_registry_item(str(EXAMPLE))
    assert list(Registry().read_registry().values()) == [str(EXAMPLE.resolve())]


def test_exit_codes_values():
    assert ExitCodes.FILE_NOT_FOUND.value == 1
    values = [c.value for c in ExitCodes]
    assert values == list(range(1, len(values) + 1))  # unique, contiguous


@pytest.mark.parametrize('value', [None, ''])
def test_defaults_to_home(home, monkeypatch, value):
    if value is not None:
        monkeypatch.setenv('SIGIL_REGISTRY_PATH', value)

    path = Registry().registry_path
    assert path == home / '.sigil' / 'registry'
    assert path.is_file()


def test_env_overrides_home(home, tmp_path, monkeypatch):
    target = tmp_path / 'nested' / 'dir' / 'registry'
    monkeypatch.setenv('SIGIL_REGISTRY_PATH', str(target))

    registry = Registry()
    registry.write_registry('app', tmp_path)

    assert registry.registry_path == target
    assert Registry().read_registry() == {'app': str(tmp_path)}
    assert not (home / '.sigil').exists()


def test_existing_registry_is_not_overwritten(tmp_path, monkeypatch):
    target = tmp_path / 'registry'
    target.write_text(f'app:{tmp_path}\n')
    monkeypatch.setenv('SIGIL_REGISTRY_PATH', str(target))

    assert Registry().read_registry() == {'app': str(tmp_path)}
