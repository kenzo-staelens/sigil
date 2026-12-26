Keys, names and the command tree
================================

A definition file maps *keys* to command definitions:

.. code-block:: yaml

   remote_add:            # the key
     name: add            # the name
     parent: remote       # the key of another command

Why two identifiers? Because names only need to be unique among siblings:
``remote add`` and ``user add`` both exist. A flat file of commands needs
something globally unique to refer to, and that is the key.

.. list-table::
   :header-rows: 1

   * -
     - Key
     - Name
   * - Appears in
     - ``parent`` of other commands
     - command line, ``--help``, ``inherit`` / ``depends``
   * - Must be unique
     - across all loaded files
     - among siblings
   * - Special value
     - ``root`` for the entry point
     - -

The tree
--------

``root`` is the only required key. Everything else points at its parent with
``parent``. A command whose parent does not exist cannot be attached and is
reported as orphaned (and left out).

Files are only a storage convention, and they may live in subdirectories
(``include: [yml/**/*.yml]``). Splitting is free; sigil merges every file
listed in ``include``. A natural split is one file per subcommand directly under
root, with deeper commands next to their top-level ancestor, so the file layout
mirrors the first level of the CLI.

``parent`` is not argparse's ``parents``
----------------------------------------

``parent`` is structural: *where this command sits*. argparse's ``parents``
copy arguments from one parser to another. Sigil exposes that second idea as
:doc:`inherit <inheritance>` and reserves the ``parents`` keyword.

How a command is found at run time
----------------------------------

argparse stores the chosen subcommand of each level in the namespace.
Sigil gives each of those destinations a predictable name,
``_sigil_internal_<command name>``, and the :class:`~sigil.stages.ScriptLoader`
walks the tree reading them. For the root the *root's* ``name`` is used. Because
the destination is derived from the name, a subcommand with the same name as its
parent would collide with it. Give it a ``dest`` and its destination becomes
``_sigil_internal_<command name>_<dest>``. For the same reason a command name
must not be confused with an argument of the same name.
