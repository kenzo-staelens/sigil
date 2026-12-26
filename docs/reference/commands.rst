Commands
========

A command definition is a mapping in a definition file. The key ``root`` is the
entry point; every other command refers to its parent by key.

Fields
------

.. list-table::
   :header-rows: 1
   :widths: 18 14 68

   * - Field
     - Applies to
     - Description
   * - ``name``
     - all (required)
     - Name: the program name for root, the word typed for subcommands.
       Unique among siblings.
   * - ``parent``
     - subcommands
     - Key of the parent command.
   * - ``help``
     - subcommands
     - Help text shown in the parent's help. Missing help is flagged by
       ``sigil validate``.
   * - ``script``
     - all
     - Module name (no ``.py``) inside the effective ``script_dir``.
   * - ``script_dir``
     - all
     - Directory relative to the config root. A command uses its own or the
       closest ancestor's.
   * - ``args``
     - all
     - Argument definitions, see :doc:`arguments`.
   * - ``default``
     - subcommands
     - Use this subcommand when none is given. Last one among siblings wins.
   * - ``load``
     - all
     - ``false`` detaches the command and its subtree. Default ``true``.
   * - ``requirements``
     - all
     - pip requirement strings, read by ``sigil requirements``.
   * - ``inherit``
     - all
     - Names (root command names) of sigils from ``depends`` to inherit.
   * - ``known_args``
     - root
     - ``true``: ``parse_known_args``, leftovers in ``ctx['other_args']``.
       Default ``false``.
   * - ``dest``
     - all
     - Suffix for the internal destination (see below). Set it when a
       subcommand has the same ``name`` as its parent, so the two do not share
       a destination and every script runs.
   * - anything else
     - all
     - Passed to :class:`argparse.ArgumentParser` (``description``, ``epilog``,
       ``add_help``, ``aliases``, ...).

Not accepted: ``formatter_class`` (not serialisable) and ``parents`` (use
``inherit``). They are ignored with a warning.

A command without ``name`` is dropped with an error.

Validation rules
----------------

* Two siblings with the same ``name`` under one parent: the later is ignored.
* Two entries with the same key: the later is ignored.
* A ``parent`` that does not exist: orphaned, not attached.
* Several ``default`` siblings: the last wins.
* A command with subcommands but no chosen one: help is printed, nothing runs.

Internal destination
--------------------

The chosen subcommand of each command is stored in
``args._sigil_internal_<command name>`` (the root uses the root's ``name``).
When the command sets ``dest``, it is
``args._sigil_internal_<command name>_<dest>`` instead.
