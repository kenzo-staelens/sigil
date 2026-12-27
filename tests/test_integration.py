import contextlib
import json
import re
import sys
from unittest.mock import patch

import pytest
import yaml

from sigil import (
    Argument,
    Builder,
    FilesystemScriptSource,
    JSONSource,
    LibArgParser,
    ParserConfig,
    ScriptLoader,
    YmlSource,
    run_from_config,
)


def test_integration_run_from_config_with_capsys(tmp_path, capsys):
    """Test run_from_config and capture output."""
    # Same setup as above
    manifest = tmp_path / 'manifest.yml'
    (tmp_path / 'yml').mkdir()
    manifest.write_text("""
include:
    - yml/*.yml
""")

    root_data = {'root': {'name': 'hello', 'script_dir': 'scripts'}}
    (tmp_path / 'yml/root.yml').write_text(yaml.dump(root_data))

    hello_data = {
        'hello_cmd': {
            'name': 'hello',
            'parent': 'root',
            'script': 'hello',
            'args': [{'name': '--name', 'default': 'world'}],
        }
    }
    (tmp_path / 'yml/hello.yml').write_text(yaml.dump(hello_data))

    script_dir = tmp_path / 'scripts'
    script_dir.mkdir()
    script_file = script_dir / 'hello.py'
    script_file.write_text(
        "import argparse\ndef run(args, ctx):\n    print(f'Hello, {args.name}!')\n"
    )

    with patch.object(sys, 'argv', ['prog', 'hello', '--name', 'Sigil']):
        run_from_config(str(tmp_path))

    captured = capsys.readouterr()
    assert captured.out.strip() == 'Hello, Sigil!'


def test_integration_run_from_config_with_unknown_args(tmp_path, capsys):
    """Test run_from_config and capture output."""
    # Same setup as above
    manifest = tmp_path / 'manifest.yml'
    manifest.write_text("""
include:
    - root.yml
    - hello.yml
""")

    root_data = {
        'root': {
            'name': 'hello',
            'script_dir': 'scripts',
            'known_args': False,
        }
    }
    (tmp_path / 'root.yml').write_text(yaml.dump(root_data))

    hello_data = {
        'hello_cmd': {
            'name': 'hello',
            'parent': 'root',
            'script': 'hello',
            'args': [{'name': '--name', 'default': 'world'}],
        }
    }
    (tmp_path / 'hello.yml').write_text(yaml.dump(hello_data))

    script_dir = tmp_path / 'scripts'
    script_dir.mkdir()
    script_file = script_dir / 'hello.py'
    script_file.write_text(
        "import argparse\ndef run(args, ctx):\n    print(ctx['other_args'])\n"
    )

    with patch.object(sys, 'argv', ['prog', 'hello', '--name', 'Sigil', '--unknown']):
        with pytest.raises(SystemExit):
            run_from_config(str(tmp_path))
        root_data['root']['known_args'] = True
        (tmp_path / 'root.yml').write_text(yaml.dump(root_data))

        run_from_config(str(tmp_path))

    captured = capsys.readouterr()
    assert captured.out.strip() == "['--unknown']"


def test_builder_required_args():
    """Test that positional args are marked required."""
    parser = LibArgParser()
    arg = Argument.factory(name='positional', required=False)  # type: ignore that's what kwargs is
    Builder.attach_argument(parser, arg)

    # Required positional arguments have required=True by argparse
    # required False should be ignored
    action = next(a for a in parser._actions if a.dest == 'positional')
    assert action.required is True


def test_script_loader_no_subcommand(capsys):
    """Test that when no subcommand is given, help is printed and sys.exit is called."""
    # Build a parser with a subparser
    root = ParserConfig.factory(
        name='mycli',
        subparsers={'foo': ParserConfig.factory(name='foo', script='foo')},
    )
    parser = Builder.build(root)
    data = {'root': root}
    args = parser.parse_args([])  # no subcommand
    # get_scripts will print help and sys.exit
    with pytest.raises(SystemExit):
        ScriptLoader(FilesystemScriptSource, parser, args).get_scripts(
            'root', data, None
        )
    captured = capsys.readouterr()
    assert 'usage:' in captured.out or 'usage:' in captured.err


@pytest.mark.parametrize(
    ('datasource', 'extension', 'dump'),
    [(YmlSource, 'yml', yaml.dump), (JSONSource, 'json', json.dumps)],
)
def test_legacy_list_manifest(tmp_path, capsys, datasource, extension, dump):
    """Legacy include lists are supported but do not define dependencies."""
    manifest = f'manifest.{extension}'
    config = f'config.{extension}'
    (tmp_path / manifest).write_text(dump([config]))
    (tmp_path / config).write_text(
        dump(
            {
                'root': {'name': 'test', 'script_dir': 'scripts'},
                'hello': {'name': 'hello', 'parent': 'root', 'script': 'hello'},
            }
        )
    )
    (tmp_path / 'scripts').mkdir()
    (tmp_path / 'scripts' / 'hello.py').write_text(
        "def run(args, ctx):\n    print('hello')\n"
    )

    with patch.object(sys, 'argv', ['prog', 'hello']):
        with pytest.warns(FutureWarning, match='Legacy-style manifests are deprecated'):
            run_from_config(tmp_path, datasource, manifest)
    assert capsys.readouterr().out.strip() == 'hello'


@pytest.mark.parametrize(
    'argv',
    [
        ['database', 'upgrade'],
        ['db', 'upgrade'],
        ['database', 'up'],
        ['db', 'u'],
    ],
)
def test_aliases_run_the_aliased_command(tmp_path, capsys, argv):
    commands = {
        'root': {'name': 'app', 'script_dir': 'scripts'},
        'db': {
            'name': 'database',
            'parent': 'root',
            'help': 'db',
            'aliases': ['db'],
        },
        'up': {
            'name': 'upgrade',
            'parent': 'db',
            'help': 'up',
            'aliases': ['up', 'u'],
            'script': 'up',
        },
    }
    (tmp_path / 'manifest.yml').write_text(yaml.dump({'include': ['cmds.yml']}))
    (tmp_path / 'cmds.yml').write_text(yaml.dump(commands))
    (tmp_path / 'scripts').mkdir()
    (tmp_path / 'scripts' / 'up.py').write_text(
        'def run(args, ctx):\n    print("upgraded")\n'
    )
    with patch.object(sys, 'argv', ['app', *argv]):
        run_from_config(tmp_path, YmlSource)

    assert capsys.readouterr().out.split() == ['upgraded']


def _default_tree(**run_arg):
    args = {'name': '--port', **run_arg}
    run = ParserConfig.factory(
        name='run', default=True, args=[Argument.factory(**args)]
    )
    return ParserConfig.factory(name='app', subparsers={'run': run})


def test_default_subcommand_populates_its_arguments():
    parser = Builder.build(_default_tree(type='int', default=8080))
    args = parser.parse_args([])
    assert args.port == 8080
    assert args == parser.parse_args(['run'])


def test_default_subcommand_enforces_required_arguments(capsys):
    parser = Builder.build(_default_tree(required=True))
    with pytest.raises(SystemExit):
        parser.parse_args([])
    assert '--port' in capsys.readouterr().err


@pytest.mark.parametrize('argv', [[], ['db']])
def test_nested_default_subcommand(argv):
    factory_args = {'name': '--format', 'default': 'text'}
    status = ParserConfig.factory(
        name='status',
        default=True,
        args=[Argument.factory(**factory_args)],
    )
    db = ParserConfig.factory(name='db', default=True, subparsers={'status': status})
    root = ParserConfig.factory(name='app', subparsers={'db': db})

    args = Builder.build(root).parse_args(argv)

    assert args == Builder.build(root).parse_args(['db', 'status'])
    assert args.format == 'text'


def _app(tmp_path, commands, scripts=('kept', 'off', 'child', 'outer', 'inner')):
    """Write an app project with one print-your-name script per name."""
    (tmp_path / 'manifest.yml').write_text(yaml.dump({'include': ['cmds.yml']}))
    (tmp_path / 'cmds.yml').write_text(yaml.dump(commands))
    (tmp_path / 'scripts').mkdir()
    for name in scripts:
        (tmp_path / 'scripts' / f'{name}.py').write_text(
            f'def run(args, ctx):\n    print("{name}")\n'
        )
    return tmp_path


def _run_app(path, *argv):
    with patch.object(sys, 'argv', ['app', *argv]):
        run_from_config(path, YmlSource)


def _same_name_commands(inner_dest):
    inner = {'name': 'user', 'parent': 'outer', 'help': 'h', 'script': 'inner'}
    if inner_dest:
        inner['dest'] = inner_dest
    return {
        'root': {'name': 'app', 'script_dir': 'scripts'},
        'outer': {'name': 'user', 'parent': 'root', 'help': 'h', 'script': 'outer'},
        'inner': inner,
        'leaf': {'name': 'leaf', 'parent': 'inner', 'help': 'h', 'script': 'kept'},
    }


def test_same_name_subcommand_with_dest_runs_all_scripts(tmp_path, capsys):
    path = _app(tmp_path, _same_name_commands('inner'))

    _run_app(path, 'user', 'user', 'leaf')

    assert capsys.readouterr().out.split() == ['outer', 'inner', 'kept']


def test_same_name_subcommand_without_dest_collides(tmp_path, capsys):
    """Documents why dest exists: both levels share one destination."""
    path = _app(tmp_path, _same_name_commands(None))

    with contextlib.suppress(SystemExit):
        _run_app(path, 'user', 'user', 'leaf')

    assert capsys.readouterr().out.split() != ['outer', 'inner', 'kept']


UNLOADED_COMMANDS = {
    'root': {'name': 'app', 'script_dir': 'scripts'},
    'kept': {'name': 'kept', 'parent': 'root', 'help': 'h', 'script': 'kept'},
    'off': {
        'name': 'off',
        'parent': 'root',
        'help': 'h',
        'script': 'off',
        'load': False,
    },
    'off_child': {'name': 'child', 'parent': 'off', 'help': 'h', 'script': 'child'},
    'off_grandchild': {
        'name': 'grandchild',
        'parent': 'off_child',
        'help': 'h',
        'script': 'child',
    },
}


def test_loaded_sibling_of_unloaded_command_runs(tmp_path, capsys):
    path = _app(tmp_path, UNLOADED_COMMANDS)

    _run_app(path, 'kept')

    assert capsys.readouterr().out.split() == ['kept']


@pytest.mark.parametrize(
    'argv', [['off'], ['off', 'child'], ['off', 'child', 'grandchild']]
)
def test_unloaded_command_and_descendants_are_not_runnable(tmp_path, capsys, argv):
    path = _app(tmp_path, UNLOADED_COMMANDS)

    with pytest.raises(SystemExit) as info:
        _run_app(path, *argv)

    captured = capsys.readouterr()
    assert info.value.code == 2  # argparse: invalid choice
    assert 'invalid choice' in captured.err
    assert captured.out == ''


def test_unloaded_command_is_hidden_from_help(tmp_path, capsys):
    path = _app(tmp_path, UNLOADED_COMMANDS)

    with pytest.raises(SystemExit):
        _run_app(path, '--help')

    out = capsys.readouterr().out
    assert 'kept' in out
    assert not re.search(r'\boff\b', out)


def test_unloaded_command_definition_is_truncated(tmp_path, caplog):
    """Test that an unloaded command's other keys are never validated."""
    commands = {
        **UNLOADED_COMMANDS,
        'off': {
            'name': 'off',
            'parent': 'root',
            'load': False,
            'args': 'not a valid argument list',
        },
    }
    path = _app(tmp_path, commands)

    with caplog.at_level('WARNING'):
        _run_app(path, 'kept')

    assert 'invalid argument definition' not in caplog.text


def test_duplicate_key_after_unloaded_entry_is_ignored(tmp_path, caplog):
    """Test that a later include cannot re-enable an unloaded key."""
    (tmp_path / 'manifest.yml').write_text(yaml.dump({'include': ['a.yml', 'b.yml']}))
    (tmp_path / 'a.yml').write_text(
        yaml.dump(
            {
                'root': {'name': 'app', 'script_dir': 'scripts'},
                'cmd': {'name': 'cmd', 'parent': 'root', 'load': False},
            }
        )
    )
    (tmp_path / 'b.yml').write_text(
        yaml.dump(
            {
                'cmd': {'name': 'cmd', 'parent': 'root', 'help': 'h', 'script': 'kept'},
            }
        )
    )

    with caplog.at_level('WARNING'), pytest.raises(SystemExit):
        _run_app(tmp_path, 'cmd')

    assert 'already defined, ignoring' in caplog.text
