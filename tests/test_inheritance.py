import sys
from pathlib import Path
from unittest.mock import patch

import pytest
import yaml

from sigil import ExitCodes, Registry, run_from_config
from sigil.datasource import YmlSource
from sigil.entrypoint import load_from_config


def _make_sigil(root: Path, root_def: dict, depends=None, extra=None) -> Path:
    root.mkdir(parents=True)
    manifest = {'include': ['root.yml']}
    if depends:
        manifest['depends'] = depends
    (root / 'manifest.yml').write_text(yaml.dump(manifest))
    (root / 'root.yml').write_text(yaml.dump({'root': root_def} | (extra or {})))
    return root


@pytest.fixture
def lib(tmp_path):
    path = _make_sigil(
        tmp_path / 'lib',
        {
            'name': 'lib',
            'add_help': False,  # argparse rule: parents must not add -h
            'args': [{'name': '--verbose', 'action': 'store_true'}],
        },
    )
    Registry().write_registry('lib', path)
    return path


def test_inherit_pulls_dependency_args_into_root(tmp_path, lib):
    app = _make_sigil(
        tmp_path / 'app',
        {
            'name': 'app',
            'inherit': ['lib'],
            'args': [{'name': '--own', 'default': 'x'}],
        },
        depends=['lib'],
    )

    resolved, parser = load_from_config(app, YmlSource)

    assert len(resolved.parents) == 1  # live dependency parser attached
    ns = parser.parse_args(['--verbose', '--own', 'y'])
    assert ns.verbose is True  # inherited from lib
    assert ns.own == 'y'  # own arg still works


def test_no_inherit_means_no_inherited_args(tmp_path, lib):
    app = _make_sigil(tmp_path / 'app', {'name': 'app'}, depends=['lib'])

    resolved, parser = load_from_config(app, YmlSource)

    assert resolved.parents == []
    with pytest.raises(SystemExit):
        parser.parse_args(['--verbose'])


def test_load_registers_the_consuming_sigil(tmp_path, lib):
    app = _make_sigil(tmp_path / 'app', {'name': 'app'})

    load_from_config(app, YmlSource)

    assert Registry().read_registry()['app'] == str(app)


def test_inherit_without_depends_is_ignored(tmp_path, lib, caplog):
    app = _make_sigil(tmp_path / 'app', {'name': 'app', 'inherit': ['lib']})

    resolved, _ = load_from_config(app, YmlSource)

    assert resolved.parents == []  # not declared in depends -> not loaded


def test_unregistered_dependency_exits(tmp_path):
    app = _make_sigil(tmp_path / 'app', {'name': 'app'}, depends=['ghost'])

    with pytest.raises(SystemExit) as e:
        load_from_config(app, YmlSource)

    assert e.value.code == ExitCodes.MISSING_DEPENDENCY.value


def test_run_from_config_with_inherited_arg(tmp_path, lib, capsys):
    app = _make_sigil(
        tmp_path / 'app',
        {'name': 'app', 'script_dir': 'scripts', 'script': 'main', 'inherit': ['lib']},
        depends=['lib'],
    )
    (app / 'scripts').mkdir()
    (app / 'scripts' / 'main.py').write_text(
        'def run(args, ctx):\n    print(f"verbose={args.verbose}")\n'
    )

    with patch.object(sys, 'argv', ['prog', '--verbose']):
        run_from_config(str(app), YmlSource)

    assert capsys.readouterr().out.strip() == 'verbose=True'


def test_inherit_pulls_dependency_args_into_subcommand(tmp_path, lib):
    app = _make_sigil(
        tmp_path / 'app',
        {'name': 'app'},
        depends=['lib'],
        extra={
            'sub': {
                'name': 'sub',
                'parent': 'root',
                'help': 'sub',
                'inherit': ['lib'],
                'args': [{'name': '--own', 'default': 'x'}],
            }
        },
    )

    resolved, parser = load_from_config(app, YmlSource)

    assert len(resolved.subparsers['sub'].parents) == 1  # attached by resolver
    ns = parser.parse_args(['sub', '--verbose', '--own', 'y'])
    assert ns.verbose is True  # inherited from lib, on the subcommand
    assert ns.own == 'y'


def test_long_form_depends_selects_datasource(tmp_path, lib):
    app = _make_sigil(
        tmp_path / 'app',
        {'name': 'app', 'inherit': ['lib']},
        depends=[{'name': 'lib', 'datasource': 'YmlSource'}],
    )

    resolved, parser = load_from_config(app, YmlSource)

    assert len(resolved.parents) == 1
    assert parser.parse_args(['--verbose']).verbose is True
