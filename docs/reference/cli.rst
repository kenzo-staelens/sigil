Management CLI
==============

The ``sigil`` executable (``python -m sigil`` also works).

.. code-block:: text

   sigil [--version] [--datasource {JSONSource,YmlSource}] <command> ...

``--datasource`` applies to every command and defaults to ``YmlSource`` when
PyYAML is available, otherwise ``JSONSource``. Place it *before* the command.

``sigil init NAME [--dir DIR]``
   Scaffold ``DIR/NAME`` (default ``.``): ``manifest.yml``, ``main.py``,
   ``yml/root.yml``, ``scripts/root.py``. Exits ``7`` if the target exists.

``sigil validate [PATH] [--manifest FILE]``
   Load the project as a run would and report problems. Resolves dependencies
   and checks ``script_dir`` values, script files, help texts, orphans and
   clashes. Exit ``0`` clean, ``1`` warnings, ``2`` errors. Prints each message
   to stderr.

``sigil tree [PATH]``
   Print the command tree, including subcommands merged in from inherited
   sigils (dependencies must be in the registry).

``sigil requirements [PATH] [-o FILE]``
   Write ``requirements.txt`` (default) from the ``requirements`` of loaded
   commands. Asks before overwriting; writes nothing when empty.

``sigil link [PATH]``
   Add the sigil at ``PATH`` to ``~/.sigil/registry`` under its root command name.

``sigil unlink NAME``
   Remove ``NAME`` (a root command name) from ``~/.sigil/registry``. Only the
   entry is removed, the sigil's files are left alone. Exits ``1`` if ``NAME``
   is not in the registry.

``PATH`` defaults to ``.``.
