Troubleshooting
===============

Start with ``sigil validate .``. It reports most of the following. Messages
are logged by ``sigil.*`` loggers; see :doc:`../reference/diagnostics` for the
full list.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Symptom
     - Cause and fix
   * - ``Command x may be orphaned``
     - ``parent`` names a key that does not exist (or is not loaded). Remember
       ``parent`` is the *key* of the other command, not its ``name``.
   * - Command silently missing from ``--help``
     - The file is not in ``include``, the command has ``load: false``, or it
       was dropped as a duplicate (same key in two files, or same
       ``parent`` + ``name`` pair). Look for ``already defined, ignoring`` /
       ``found duplicated command`` warnings.
   * - ``failed to parse config 'x', ignoring``
     - the definition is missing ``name`` or has an unusable field. The rest of
       the tree still loads, so the command just disappears.
   * - Exit code 9
     - a script could not be loaded: ``script_dir`` is not resolvable, the
       ``.py`` file is missing, or it raised on import. The log line names it.
   * - ``script x defined on y but no script dir defined``
     - no ``script_dir`` on the command or any ancestor.
   * - ``invalid choice`` for an inherited subcommand
     - the sigil is not in ``depends``, or ``inherit`` is not set on the
       command you are calling under. ``inherit`` only works for names that are
       also listed in ``depends``.
   * - Exit code 6
     - a ``depends`` name is not in the registry: ``sigil link <path>``. Use the
       root command name of the dependency.
   * - ``registry key x exists ... skipping``
     - another path is already registered under that name. The first wins; edit
       ``~/.sigil/registry`` to change it.
   * - ``unable to find builtin type 'x'``
     - ``type`` must name a Python builtin (``int``, ``float``, ...).
   * - ``parser kwarg 'parents' unsupported``
     - use ``inherit`` to attach other sigils. ``dest`` and ``formatter_class``
       are also not available.
   * - Help is printed instead of running anything
     - the command has subcommands and none was given. Add a
       :doc:`default <default-subcommand>` or choose one.
   * - Two sigils' ``scripts/root.py`` overwrite each other
     - they should not on 1.7+; modules are namespaced per sigil directory. On
       older versions, rename them.
   * - Changes to YAML have no effect
     - ``run_from_config`` gets a path; check it points at the directory you are
       editing, and that you do not run an installed copy.

Turn up logging
---------------

Sigil uses the standard :mod:`logging` module. Informational messages (for
example what was registered or unloaded) are hidden by default:

.. code-block:: python

   import logging
   logging.basicConfig(level=logging.INFO)
