# a command that inherits a sigil WITH subcommands
# and defines its own subcommands (the inherit_app example)
import sys
from pathlib import Path
from unittest.mock import patch

import pytest
import yaml

from sigil import Registry, run_from_config
from sigil.datasource import YmlSource


def _script(dir_: Path, name: str, label: str) -> None:
    dir_.mkdir(parents=True, exist_ok=True)
    (dir_ / f'{name}.py').write_text(f'def run(args, ctx):\n    print("{label}")\n')


def _sigil(root: Path, commands: dict, depends=None) -> Path:
    root.mkdir(parents=True)
    manifest = {'include': ['cmds.yml']}
    if depends:
        manifest['depends'] = depends
    (root / 'manifest.yml').write_text(yaml.dump(manifest))
    (root / 'cmds.yml').write_text(yaml.dump(commands))
    return root


@pytest.fixture
def lib(tmp_path):
    # lib -> lib_root ; lib test -> lib_test
    path = _sigil(
        tmp_path / 'lib',
        {
            'root': {
                'name': 'lib',
                'add_help': False,
                'script_dir': 'scripts',
                'script': 'root',
                'args': [{'name': '--verbose', 'action': 'store_true'}],
            },
            'test': {'name': 'test', 'parent': 'root', 'script': 'test'},
        },
    )
    _script(path / 'scripts', 'root', 'lib_root')
    _script(path / 'scripts', 'test', 'lib_test')
    Registry().write_registry('lib', path)
    return path


@pytest.fixture
def app(tmp_path, lib):
    # app -> app_root ; app calc (inherits lib) -> calc ; app calc add -> add
    path = _sigil(
        tmp_path / 'app',
        {
            'root': {'name': 'app', 'script_dir': 'scripts', 'script': 'root'},
            'calc': {
                'name': 'calc',
                'parent': 'root',
                'script': 'calc',
                'inherit': ['lib'],
            },
            'add': {
                'name': 'add',
                'parent': 'calc',
                'script': 'add',
                'args': [{'name': 'a', 'type': 'int'}],
            },
        },
        depends=['lib'],
    )
    _script(path / 'scripts', 'root', 'app_root')
    _script(path / 'scripts', 'calc', 'calc')
    _script(path / 'scripts', 'add', 'add')
    return path


@pytest.mark.parametrize(
    'argv, expected',
    [
        # own subcommand: inherited root script, own script, own subcommand
        (['calc', 'add', '1'], ['app_root', 'lib_root', 'calc', 'add']),
        # inherited subcommand: inherited root, inherited subcommand, own script
        (['calc', 'test'], ['app_root', 'lib_root', 'calc', 'lib_test']),
        # inherited args still available next to the subcommands
        (['calc', '--verbose', 'add', '1'], ['app_root', 'lib_root', 'calc', 'add']),
    ],
)
def test_own_and_inherited_subcommands_both_work(app, capsys, argv, expected):
    with patch.object(sys, 'argv', ['app', *argv]):
        run_from_config(str(app), YmlSource)

    cap = capsys.readouterr().out.split()
    assert cap == expected
