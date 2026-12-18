Test your CLI
=============

``run_from_config`` reads :data:`sys.argv`, so a test patches ``sys.argv`` and
calls it. Two traps: sigil writes to ``~/.sigil/registry`` on every run, and a
failed parse raises :class:`SystemExit`.

.. code-block:: python

   import sys
   from pathlib import Path

   import pytest
   from sigil import run_from_config

   PROJECT = Path(__file__).parent.parent        # where manifest.yml lives


   @pytest.fixture(autouse=True)
   def isolated_home(tmp_path, monkeypatch):
       # keeps the registry out of your real home
       monkeypatch.setattr(Path, "home", lambda: tmp_path)


   def invoke(monkeypatch, *argv):
       monkeypatch.setattr(sys, "argv", ["mycli", *argv])
       run_from_config(PROJECT)


   def test_add(tmp_path, monkeypatch, capsys):
       invoke(monkeypatch, "--store", str(tmp_path / "t.json"), "add", "buy", "milk")
       assert "added #1" in capsys.readouterr().out


   def test_bad_flag(monkeypatch):
       with pytest.raises(SystemExit) as exc:
           invoke(monkeypatch, "add", "--nope")
       assert exc.value.code == 2        # argparse usage error

Also worth a test: that the configuration itself is clean.

.. code-block:: python

   from sigil.cli_tools.validate import validate_project

   def test_validates():
       validate_project(PROJECT)   # exits non-zero on warnings and errors

Do not use ``HOME=...`` to isolate the registry under pytest: changing ``HOME``
can hide user site packages from your test run. Patching ``Path.home`` is
safer.

Scripts are plain functions; test their logic directly by calling
``run(argparse.Namespace(...), {})`` when you do not need the parser.

.. note::

   Modules loaded by the filesystem script source are cached in
   :data:`sys.modules` under ``<sigil dir>.<script dir>.<script>``. State kept
   at module level survives between tests in one process.
