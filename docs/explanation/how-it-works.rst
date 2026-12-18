How sigil works
===============

Calling :func:`~sigil.run_from_config` runs a fixed pipeline. Each stage is
small and replaceable on its own, and each one is a class in
:mod:`sigil.stages`.

.. code-block:: text

   manifest.yml ──► Parser ──► Resolver ──► Builder ──► argparse ──► ScriptLoader
                      │           ▲                                      │
                 DataSource   dependencies                         ScriptSource

1. Parse
--------

The :class:`~sigil.stages.Parser` asks the datasource for the manifest's file
list (``include``, globs expanded) and then for each file's raw content. For
every top level key it:

* drops entries marked ``load: false`` (keeping a stub so their children are not
  reported as orphans),
* converts argument dictionaries into :class:`~sigil.models.Argument` and
  :class:`~sigil.models.ArgumentGroup` objects,
* removes duplicates: the same key in two files (first wins, warning), or two
  siblings with the same ``name`` under one parent,
* builds one :class:`~sigil.models.ParserConfig` per command. Entries that fail
  to build are logged and dropped instead of aborting the whole load.

At this point the result is a flat ``{key: ParserConfig}`` dictionary.

2. Resolve
----------

The :class:`~sigil.stages.Resolver` turns the flat dictionary into a tree by
following each ``parent`` key. It makes repeated passes until nothing more can
be attached, so file order does not matter. What is left over is reported as
orphaned. If a command declares ``inherit``, the
dependency sigils (loaded recursively through
:meth:`~sigil.stages.Resolver.load_dependencies`) are attached there, see
:doc:`inheritance`. Inheriting on a subcommand is how you splice a whole sigil
in as one branch of another.

3. Build
--------

The :class:`~sigil.stages.Builder` walks the tree and creates the real
:class:`argparse.ArgumentParser`: arguments, groups, mutex groups and one
subparsers action per command that has subcommands. It also hooks up
``argcomplete`` and applies ``default`` subcommands.

4. Run
------

``run_from_config`` calls ``parse_args`` (or ``parse_known_args`` when the root
sets ``known_args``). Then the :class:`~sigil.stages.ScriptLoader` walks the
tree *following what argparse recorded*, collecting
``(config_root, script_dir, script)`` triples in order, and executes them one
at a time through the :class:`~sigil.ScriptSource`, each receiving the same
``args`` and ``ctx``. See :doc:`script-resolution`.

What sigil does not do
----------------------

It does not wrap argparse: arguments and parser options are passed through,
so error messages, ``--help`` and exit status 2 for usage errors are argparse's.
It does not validate your script's behaviour or sandbox it; scripts are plain
Python run in the same process.
