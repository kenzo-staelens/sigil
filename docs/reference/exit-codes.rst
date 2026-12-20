Exit codes
==========

:class:`sigil.ExitCodes`:

.. list-table::
   :header-rows: 1

   * - Code
     - Name
     - Meaning
   * - 1
     - ``FILE_NOT_FOUND``
     - A referenced file was not found, or ``sigil unlink`` got a name that is
       not in the registry.
   * - 2
     - ``MISSING_DATASOURCE``
     - The datasource name is unknown.
   * - 3
     - ``MISSING_MANIFEST``
     - The manifest is missing or empty.
   * - 4
     - ``BAD_MANIFEST``
     - A file could not be parsed.
   * - 5
     - ``MISSING_ROOT``
     - No ``root`` command is defined.
   * - 6
     - ``MISSING_DEPENDENCY``
     - A ``depends`` name is not in the registry.
   * - 7
     - ``NAME_EXISTS``
     - ``sigil init`` target exists.
   * - 8
     - ``BAD_COMMAND``
     - A command that needs a subcommand ran without one. The help text is
       printed, then the process exits ``8``.
   * - 9
     - ``MISSING_SCRIPT``
     - A script could not be loaded.

Also: argparse usage errors exit ``2`` (this is argparse's, not sigil's).
``sigil validate`` itself uses ``0`` / ``1`` / ``2`` as described in
:doc:`cli`.
