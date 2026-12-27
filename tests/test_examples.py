import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from sigil import Registry, run_from_config
from sigil.datasource import YmlSource

EXAMPLES = Path(__file__).parent.parent / 'examples'


def run_example(name, argv, capsys):
    with patch.object(sys, 'argv', [name, *argv]):
        run_from_config(EXAMPLES / name, YmlSource)
    return capsys.readouterr().out.splitlines()


@pytest.fixture(autouse=True)
def lib():
    Registry().write_registry('inherit_lib', EXAMPLES / 'inherit_lib')


@pytest.mark.parametrize(
    'example, argv, expected',
    [
        ('greeter', ['Ada', '--shout'], ['HELLO ADA!']),
        ('greeter', [], ['Hello World!']),
        ('mycli', ['calc', 'add', '1', '2'], ['3.0']),
        ('mycli', ['calc', '-v', 'mul', '2', '3'], ['2.0 × 3.0 = 6.0']),
        ('multi_script_dir', ['sub_a'], ['scripts/root', 'scripts/sub_a']),
        (
            'multi_script_dir',
            ['sub_b', 'deep'],
            ['scripts/root', 'more_scripts/sub_b', 'more_scripts/deep'],
        ),
        (
            'ctx_pipeline',
            ['--name', 'My App', 'build', '--clean', 'release', '--foo'],
            [
                'root -> build (clean) -> release',
                'my-app.tar.gz tagged v1',
                "unrecognised arguments: ['--foo']",
            ],
        ),
        ('arguments', [], ['status: ok']),
        (
            'arguments',
            ['export', 'a', 'b', '--json', '--tag', 'x', '--tag', 'y'],
            [
                "exporting ['a', 'b'] as json to -",
                "retries=3 ratio=0.5 level=low tags=['x', 'y']",
            ],
        ),
    ],
)
def test_example_output(example, argv, expected, capsys):
    assert run_example(example, argv, capsys) == expected


def test_mycli_fileops_bad_directory_exits_nonzero(capsys):
    with pytest.raises(SystemExit) as e:
        run_example('mycli', ['fileops', '-d', '/nonexistent', 'list'], capsys)
    assert e.value.code not in (0, None)


def test_arguments_mutex_rejects_both(capsys):
    with pytest.raises(SystemExit) as e:
        run_example('arguments', ['export', 'a', '--json', '--csv'], capsys)
    assert e.value.code == 2


def test_arguments_unloaded_command_is_absent(capsys):
    with pytest.raises(SystemExit) as e:
        run_example('arguments', ['legacy'], capsys)
    assert e.value.code == 2


@pytest.mark.parametrize(
    'argv, expected',
    [
        # lib root -> chosen lib subcommand chain -> own script
        (
            ['tools', 'doctor', 'fix'],
            [
                '[inherit_app] root',
                '[inherit_lib] root (config=config.toml)',
                '[inherit_app] tools',
                '[inherit_lib] doctor',
                '[inherit_lib] doctor fix',
            ],
        ),
        # own subcommand: lib root, own script, own subcommand
        (
            ['tools', '--config', 'x.toml', 'hash', 'abc'],
            [
                '[inherit_app] root',
                '[inherit_lib] root (config=x.toml)',
                '[inherit_app] tools',
                '[inherit_app] hash ba7816bf8f01',
            ],
        ),
    ],
)
def test_inherit_app(argv, expected, capsys):
    assert run_example('inherit_app', argv, capsys) == expected
