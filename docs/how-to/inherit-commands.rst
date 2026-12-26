Share subcommands and scripts
=============================

Inheriting a sigil does not only copy arguments; it also brings in the
subcommands of the inherited sigil and runs its scripts. Use it to give
several CLIs the same ``doctor`` or ``login`` commands.

Library
-------

.. code-block:: yaml

   # lib/yml/root.yml
   root:
     name: lib
     add_help: false
     script: root
     script_dir: scripts

   # lib/yml/doctor.yml
   doctor:
     name: doctor
     parent: root
     help: check the setup
     script: doctor

Consumer
--------

.. code-block:: yaml

   # manifest.yml
   depends: [lib]

   # yml/tools.yml
   tools:
     name: tools
     parent: root
     script: tools
     inherit: [lib]

   tools_hash:
     name: hash
     parent: tools
     script: tools_hash

``mycli tools doctor`` and ``mycli tools hash`` now both exist under
``tools``. For ``mycli tools doctor`` the scripts run as
``lib/root``, ``tools``, ``lib/doctor``, in that order; for ``mycli tools hash``
as ``lib/root``, ``tools``, ``tools_hash``.

To see it, run ``examples/inherit_lib`` through ``sigil link`` and then
``python examples/inherit_app/main.py tools doctor fix``.

Things to know
--------------

* Scripts of the inherited sigil load from *its* directory and
  ``script_dir``, not yours.
* If the consumer defines a subcommand with the same name as an inherited one,
  the consumer's wins and the inherited one is ignored with a warning. ``sigil
  validate`` reports it.
* The inherited root script runs on every invocation of the inheriting
  command, so keep it cheap and idempotent.
* Inheriting a sigil that has subcommands, but not choosing one, prints help,
  like any command with subcommands.

.. seealso::

   :doc:`../explanation/inheritance` for the exact ordering rules.
