import json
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
    manifest = tmp_path / "manifest.yml"
    (tmp_path/'yml').mkdir()
    manifest.write_text("""
include:
    - yml/*.yml
""")

    root_data = {"root": {"name": "hello", "script_dir": "scripts"}}
    (tmp_path / "yml/root.yml").write_text(yaml.dump(root_data))

    hello_data = {
        "hello_cmd": {
            "name": "hello",
            "parent": "root",
            "script": "hello",
            "args": [{"name": "--name", "default": "world"}],
        }
    }
    (tmp_path / "yml/hello.yml").write_text(yaml.dump(hello_data))

    script_dir = tmp_path / "scripts"
    script_dir.mkdir()
    script_file = script_dir / "hello.py"
    script_file.write_text(
        "import argparse\n"
        "def run(args, ctx):\n"
        "    print(f'Hello, {args.name}!')\n"
    )

    with patch.object(sys, "argv", ["prog", "hello", "--name", "Sigil"]):
        run_from_config(str(tmp_path))

    captured = capsys.readouterr()
    assert captured.out.strip() == "Hello, Sigil!"

def test_integration_run_from_config_with_unknown_args(tmp_path, capsys):
    """Test run_from_config and capture output."""
    # Same setup as above
    manifest = tmp_path / "manifest.yml"
    manifest.write_text("""
include:
    - root.yml
    - hello.yml
""")

    root_data = {
        "root":
            {
                "name": "hello",
                "script_dir": "scripts",
                "known_args": False,
            }
        }
    (tmp_path / "root.yml").write_text(yaml.dump(root_data))

    hello_data = {
        "hello_cmd": {
            "name": "hello",
            "parent": "root",
            "script": "hello",
            "args": [{"name": "--name", "default": "world"}],
        }
    }
    (tmp_path / "hello.yml").write_text(yaml.dump(hello_data))

    script_dir = tmp_path / "scripts"
    script_dir.mkdir()
    script_file = script_dir / "hello.py"
    script_file.write_text(
        "import argparse\n"
        "def run(args, ctx):\n"
        "    print(ctx['other_args'])\n"
    )

    with patch.object(sys, "argv", ["prog", "hello", "--name", "Sigil", "--unknown"]):
        with pytest.raises(SystemExit):
            run_from_config(str(tmp_path))
        root_data['root']['known_args'] = True
        (tmp_path / "root.yml").write_text(yaml.dump(root_data))

        run_from_config(str(tmp_path))

    captured = capsys.readouterr()
    assert captured.out.strip() == "['--unknown']"

def test_builder_required_args():
    """Test that positional args are marked required."""
    parser = LibArgParser()
    arg = Argument.factory(name="positional", required=False) # type: ignore that's what kwargs is
    Builder.attach_argument(parser, arg)

    # Required positional arguments have required=True by argparse
    # required False should be ignored
    action = next(a for a in parser._actions if a.dest == "positional")
    assert action.required is True


def test_script_loader_no_subcommand(capsys):
    """Test that when no subcommand is given, help is printed and sys.exit is called."""
    # Build a parser with a subparser
    root = ParserConfig.factory(
        name="mycli",
        subparsers={"foo": ParserConfig.factory(name="foo", script="foo")},
    )
    parser = Builder.build(root)
    data = {"root": root}
    args = parser.parse_args([])  # no subcommand
    # get_scripts will print help and sys.exit
    with pytest.raises(SystemExit):
        ScriptLoader(
            None, FilesystemScriptSource
        ).get_scripts(args, "root", parser, data)
    captured = capsys.readouterr()
    assert "usage:" in captured.out or "usage:" in captured.err


@pytest.mark.parametrize(
    ("datasource", "extension", "dump"),
    [(YmlSource, "yml", yaml.dump), (JSONSource, "json", json.dumps)],
)
def test_legacy_list_manifest(tmp_path, capsys, datasource, extension, dump):
    """Legacy include lists are supported but do not define dependencies."""
    manifest = f"manifest.{extension}"
    config = f"config.{extension}"
    (tmp_path / manifest).write_text(dump([config]))
    (tmp_path / config).write_text(dump({
        "root": {"name": "test", "script_dir": "scripts"},
        "hello": {"name": "hello", "parent": "root", "script": "hello"},
    }))
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "hello.py").write_text(
        "def run(args, ctx):\n    print('hello')\n"
    )

    with patch.object(sys, "argv", ["prog", "hello"]):
        with pytest.warns(FutureWarning, match="Legacy-style manifests are deprecated"):
            run_from_config(tmp_path, datasource, manifest)
    assert capsys.readouterr().out.strip() == "hello"

@pytest.mark.parametrize('argv', [
    ['database', 'upgrade'],
    ['db', 'upgrade'],
    ['database', 'up'],
    ['db', 'u'],
])
def test_aliases_run_the_aliased_command(tmp_path, capsys, argv):
    commands = {
        'root': {'name': 'app', 'script_dir': 'scripts'},
        'db': {
            'name': 'database', 'parent': 'root', 'help': 'db',
            'aliases': ['db'],
        },
        'up': {
            'name': 'upgrade', 'parent': 'db', 'help': 'up',
            'aliases': ['up', 'u'], 'script': 'up',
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
    args = {
        'name':'--port',
        **run_arg
    }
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
    factory_args = {
        'name':'--format',
        'default':'text'
    }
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
