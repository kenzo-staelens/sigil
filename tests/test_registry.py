from pathlib import Path

from sigil.cli_tools.link import link_registry_item
from sigil.models import ExitCodes
from sigil.stages import Registry

EXAMPLE = Path(__file__).parent.parent / 'examples' / 'helloworld'


def test_registry_created_on_init(home):
    reg = Registry()
    assert reg.registry_path == home / '.sigil' / 'registry'
    assert reg.registry_path.exists()
    assert reg.read_registry() == {}


def test_write_and_read_roundtrip(home, tmp_path):
    target = tmp_path / 'proj'
    target.mkdir()
    Registry().write_registry('proj', target)
    assert Registry().read_registry() == {'proj': str(target)}


def test_write_existing_name_is_not_overwritten(home, tmp_path):
    a, b = tmp_path / 'a', tmp_path / 'b'
    a.mkdir()
    b.mkdir()
    reg = Registry()
    reg.write_registry('x', a)
    reg.write_registry('x', b)  # conflicting path: skipped
    reg.write_registry('x', a)  # same path: no duplicate
    assert reg.registry_path.read_text().count('x:') == 1
    assert reg.read_registry() == {'x': str(a)}


def test_read_skips_blank_malformed_and_missing(home, tmp_path):
    good = tmp_path / 'good'
    good.mkdir()
    reg = Registry()
    reg.registry_path.write_text(
        f'\ngood:{good}\nno_colon\na:b:c\ngone:{tmp_path / "nope"}\n'
    )
    assert reg.read_registry() == {'good': str(good)}


def test_link_registers_project(home):
    link_registry_item(str(EXAMPLE))
    assert list(Registry().read_registry().values()) == [str(EXAMPLE.resolve())]


def test_exit_codes_values():
    assert ExitCodes.FILE_NOT_FOUND.value == 1
    values = [c.value for c in ExitCodes]
    assert values == list(range(1, len(values) + 1))  # unique, contiguous
