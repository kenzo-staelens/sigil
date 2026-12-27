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
    # inherit_lib/ -> script1
    #   inherit_lib_a -> script2
    #   inherit_lib_b -> script3
    path = _sigil(
        tmp_path / 'inherit_lib',
        {
            'root': {
                'name': 'inherit_lib',
                'add_help': False,  # argparse rule: parents must not add -h
                'script_dir': 'scripts',
                'script': 'root',  # same file name as the app's root script on purpose
            },
            'a': {'name': 'inherit_lib_a', 'parent': 'root', 'script': 'a'},
            'b': {'name': 'inherit_lib_b', 'parent': 'root', 'script': 'b'},
        },
    )
    _script(path / 'scripts', 'root', 'script1')
    _script(path / 'scripts', 'a', 'script2')
    _script(path / 'scripts', 'b', 'script3')
    Registry().write_registry('inherit_lib', path)
    return path


@pytest.fixture
def app(tmp_path, lib):
    # cmd/ -> script4
    #   subcmd/ -> script5, inherits inherit_lib
    path = _sigil(
        tmp_path / 'cmd',
        {
            'root': {
                'name': 'cmd',
                'script_dir': 'scripts',
                'script': 'root',
            },
            'subcmd': {
                'name': 'subcmd',
                'parent': 'root',
                'script': 'subcmd',
                'inherit': ['inherit_lib'],
            },
        },
        depends=['inherit_lib'],
    )
    _script(path / 'scripts', 'root', 'script4')
    _script(path / 'scripts', 'subcmd', 'script5')
    return path


@pytest.mark.parametrize(
    'lib_cmd, expected',
    [
        ('inherit_lib_a', ['script4', 'script1', 'script5', 'script2']),
        ('inherit_lib_b', ['script4', 'script1', 'script5', 'script3']),
    ],
)
def test_inherited_scripts_run_in_order(app, capsys, lib_cmd, expected):
    # parent chain -> inherited (lib root, lib subcommand) -> own script
    with patch.object(sys, 'argv', ['cmd', 'subcmd', lib_cmd]):
        run_from_config(str(app), YmlSource)

    assert capsys.readouterr().out.split() == expected
