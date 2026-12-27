from unittest.mock import MagicMock, patch

import pytest

from sigil import (
    Builder,
    ExitCodes,
    FilesystemScriptSource,
    ParserConfig,
    ScriptLoader,
)


def test_script_loader_get_scripts(resolved_config):
    """Test that get_scripts returns the correct scripts."""
    # Build parser to get the Namespace
    parser = Builder.build(resolved_config)
    # Simulate args: mycli sub leaf (leaf has script leaf_script)
    args = parser.parse_args(["sub", "leaf"])

    # data structure: we have root as ParserConfig;
    # we need to pass as dict for recursive lookup
    data = {"root": resolved_config}
    scripts = ScriptLoader(
        FilesystemScriptSource,
        parser,
        args
    ).get_scripts("root", data, None)

    # The leaf script should be found
    assert (None, "scripts", "leaf_script") in scripts
    assert len(scripts) == 2


def test_script_loader_import_module(tmp_path):
    """Test that import_module correctly loads a Python module from a file."""
    # Create a dummy script
    script_dir = tmp_path / "scripts"
    script_dir.mkdir()
    script_file = script_dir / "my_script.py"
    script_file.write_text(
        "import argparse\n"
        "def run(args, ctx):\n"
        "    print('Hello')\n"
    )

    loader = ScriptLoader(FilesystemScriptSource, None, None)
    module = loader.script_source.import_module(tmp_path, "scripts", "my_script")
    assert hasattr(module, "run")
    assert module is not None
    assert callable(module.run)

@patch("sigil.script_sources.filesystem_script_source.importlib.util")
def test_script_loader_import_module_mock(mock_importlib, tmp_path):
    """Test import_module with mocked importlib to avoid actual file I/O."""
    # We'll just verify it builds the correct path and calls spec_from_file_location
    loader = ScriptLoader(FilesystemScriptSource, None, None)
    # We need to mock the spec and loader
    mock_spec = MagicMock()
    mock_importlib.spec_from_file_location.return_value = mock_spec
    mock_module = MagicMock()
    mock_importlib.module_from_spec.return_value = mock_module

    loader.script_source.import_module(tmp_path, "scripts", "my_script")

    mock_importlib.spec_from_file_location.assert_called_once_with(
        f"{tmp_path.name}.scripts.my_script",
        str(tmp_path / "scripts" / "my_script.py"),
    )
    mock_importlib.module_from_spec.assert_called_once_with(mock_spec)
    mock_spec.loader.exec_module.assert_called_once_with(mock_module)


def test_script_loader_run_scripts_teardown_order():
    """Test that teardowns run after all scripts, in reverse order."""
    calls = MagicMock()
    # a script without a teardown returns None
    calls.mid.run.return_value = None
    loader = ScriptLoader(FilesystemScriptSource, None, None)

    modules = [calls.root, calls.mid, calls.leaf]
    with patch.object(loader, "_load_scripts", return_value=modules):
        loader.run_scripts([], None, {})

    assert [name for name, _, _ in calls.mock_calls] == [
        "root.run",
        "mid.run",
        "leaf.run",

        "leaf.run()",  # teardowns returned by run
        # mid.run has no teardown
        "root.run()",
    ]


def test_script_loader_run_scripts_partial_rollback():
    """Test that a failure stops the chain and only undoes what already ran."""
    calls = MagicMock()
    calls.mid.run.side_effect = ValueError("boom")
    loader = ScriptLoader(FilesystemScriptSource, None, None)

    modules = [calls.root, calls.mid, calls.leaf]
    with patch.object(loader, "_load_scripts", return_value=modules):
        with pytest.raises(ValueError, match="boom"):
            loader.run_scripts([], None, {})

    assert [name for name, _, _ in calls.mock_calls] == [
        "root.run",
        "mid.run",
        # raised during mid
        # leaf, mid teardown (never returned) and leaf teardown (never called)
        # not executed
        "root.run()",
    ]


@pytest.mark.parametrize("exc", [SystemExit(3), KeyboardInterrupt()])
def test_script_loader_run_scripts_exit_runs_teardown(exc, caplog):
    """Test that SystemExit/KeyboardInterrupt undo what ran, then propagate."""
    calls = MagicMock()
    calls.mid.run.side_effect = exc
    loader = ScriptLoader(FilesystemScriptSource, None, None)

    modules = [calls.root, calls.mid, calls.leaf]
    with patch.object(loader, "_load_scripts", return_value=modules):
        with caplog.at_level("ERROR"), pytest.raises(type(exc)) as info:
            loader.run_scripts([], None, {})

    assert info.value is exc
    assert "exit during running scripts" in caplog.text
    assert [name for name, _, _ in calls.mock_calls] == [
        "root.run",
        "mid.run",
        "root.run()",
    ]


def test_script_loader_run_scripts_logs_exception(caplog):
    """Test that an exception in run is logged before it propagates."""
    calls = MagicMock()
    calls.root.run.side_effect = ValueError("boom")
    loader = ScriptLoader(FilesystemScriptSource, None, None)

    with patch.object(loader, "_load_scripts", return_value=[calls.root]):
        with caplog.at_level("ERROR"), pytest.raises(ValueError, match="boom"):
            loader.run_scripts([], None, {})

    assert "Exception during running scripts" in caplog.text


def test_script_loader_run_scripts_teardown_reverse_after_failure():
    """Test that collected teardowns run in reverse order after a failure."""
    order = []
    first = MagicMock()
    first.run.return_value = lambda: order.append("first")
    second = MagicMock()
    second.run.return_value = lambda: order.append("second")
    broken = MagicMock()
    broken.run.side_effect = RuntimeError("boom")
    loader = ScriptLoader(FilesystemScriptSource, None, None)

    with patch.object(loader, "_load_scripts", return_value=[first, second, broken]):
        with pytest.raises(RuntimeError):
            loader.run_scripts([], None, {})

    assert order == ["second", "first"]


def test_script_loader_import_failure_exits(tmp_path, caplog):
    """Test that a script that raises on import exits with MISSING_SCRIPT."""
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "bad.py").write_text("raise RuntimeError('import')\n")
    loader = ScriptLoader(FilesystemScriptSource, None, None)

    with caplog.at_level("CRITICAL"), pytest.raises(SystemExit) as info:
        loader._load_scripts([(tmp_path, "scripts", "bad")])

    assert info.value.code == ExitCodes.MISSING_SCRIPT.value
    assert 'failed to load script "bad"' in caplog.text


@pytest.mark.parametrize("body", ["x = 1\n", "run = 5\n"])
def test_script_loader_run_not_callable_exits(tmp_path, caplog, body):
    """Test that a script without a callable run exits with MISSING_SCRIPT."""
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "bad.py").write_text(body)
    loader = ScriptLoader(FilesystemScriptSource, None, None)

    with caplog.at_level("CRITICAL"), pytest.raises(SystemExit) as info:
        loader._load_scripts([(tmp_path, "scripts", "bad")])

    assert info.value.code == ExitCodes.MISSING_SCRIPT.value
    assert "def run not missing or not callable" in caplog.text


def test_script_loader_broken_script_prevents_all_runs(tmp_path):
    """Test that every script loads before any runs, so nothing is half applied."""
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    (scripts / "good.py").write_text(
        "from pathlib import Path\n"
        f"def run(args, ctx):\n    Path(r'{tmp_path}/ran').touch()\n"
    )
    (scripts / "bad.py").write_text("raise RuntimeError('import')\n")
    loader = ScriptLoader(FilesystemScriptSource, None, None)

    with pytest.raises(SystemExit):
        loader.run_scripts(
            [(tmp_path, "scripts", "good"), (tmp_path, "scripts", "bad")],
            None,
            {},
        )

    assert not (tmp_path / "ran").exists()


def test_script_loader_script_without_script_dir_exits(caplog):
    """Test that a script with no resolvable script_dir exits with MISSING_SCRIPT."""
    root = ParserConfig.factory(name="mycli", script="orphan")
    loader = ScriptLoader(FilesystemScriptSource, None, None)

    with caplog.at_level("CRITICAL"), pytest.raises(SystemExit) as info:
        loader.get_scripts("root", {"root": root}, None)

    assert info.value.code == ExitCodes.MISSING_SCRIPT.value
    assert "Failed to resolve script dir" in caplog.text


def test_script_loader_get_next_node_preserves_inherited_root():
    """Test that a match nested in an inherited lib keeps the deeper lib_root."""
    lib_b = ParserConfig.factory(
        name="lib_b",
        subparsers={"b": ParserConfig.factory(name="b")},
    )
    lib_a = ParserConfig.factory(
        name="lib_a",
        inherited=[("lib_b_root", lib_b)],
    )
    node = ParserConfig.factory(
        name="node",
        inherited=[("lib_a_root", lib_a)],
    )
    loader = ScriptLoader(FilesystemScriptSource, None, None)
    root, found = loader._get_next_node(node, "b")
    assert root == "lib_b_root"
    assert found is lib_b
