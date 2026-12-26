How scripts are chosen and run
==============================

Order
-----

For ``mycli admin users add`` the scripts of ``root``, ``admin``, ``users``
and ``add`` run in that order, skipping commands without a ``script``. Each can
modify ``args`` and ``ctx`` for the next. The order is the order of the
command line, outermost first.

With :doc:`inheritance <inheritance>` the path also includes the inherited
sigils, see there.

Where the file is
-----------------

For each command the loader needs a *config root* and a *script directory*:

* config root: the directory holding the manifest of the sigil that *defines*
  the command (the inherited sigil's own root for inherited commands);
* script directory: the ``script_dir`` of the command or, if absent, its closest
  ancestor, relative to that config root.

The filesystem script source then imports ``<config root>/<script_dir>/<script>.py``.
A script directory is never inherited across sigils, an inherited sigil
always uses its own.

Module names and ``sys.modules``
--------------------------------

The module is registered as ``<sigil dir name>.<script dir path>.<script>``,
for example ``mycli.scripts.add``. The prefix is the *directory name of the
sigil*, so two sigils that both have ``scripts/root.py`` do not overwrite each
other. Both the script directory and the config root are put on ``sys.path``, so scripts
can import their neighbours.

Failure
-------

If a script cannot be imported (missing file, exception during import, no
``script_dir``) sigil logs it and exits with ``MISSING_SCRIPT`` (9).

If ``run`` raises (including :class:`SystemExit` and :class:`KeyboardInterrupt`),
sigil logs an error, stops running further scripts, runs the teardown callables
collected so far in reverse order, and then re-raises the original exception.

Subcommands you did not choose do not load at all, only the path the user took
is imported.
