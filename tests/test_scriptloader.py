from unittest.mock import MagicMock, patch

import pytest

from sigil import Builder, FilesystemScriptSource, ScriptLoader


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
        None, FilesystemScriptSource
    ).get_scripts(args, "root", parser, data)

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

    loader = ScriptLoader(None, FilesystemScriptSource)
    module = loader.script_source.import_module(tmp_path, "scripts", "my_script")
    assert hasattr(module, "run")
    assert module is not None
    assert callable(module.run)

@patch("sigil.script_sources.filesystem_script_source.importlib.util")
def test_script_loader_import_module_mock(mock_importlib, tmp_path):
    """Test import_module with mocked importlib to avoid actual file I/O."""
    # We'll just verify it builds the correct path and calls spec_from_file_location
    loader = ScriptLoader(None, FilesystemScriptSource)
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
    loader = ScriptLoader(None, FilesystemScriptSource)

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
    loader = ScriptLoader(None, FilesystemScriptSource)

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
