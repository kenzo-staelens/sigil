Share arguments between CLIs
============================

Use this when several CLIs (or several subcommands) need the same options,
say ``--verbose`` and ``--config``. The shared part is a sigil of its own that
others *inherit*.

1. Create the shared sigil
--------------------------

A normal project whose root only carries arguments. Its root must set
``add_help: false``; argparse does not allow parent and child to both define
``-h``.

.. code-block:: yaml

   # shared/yml/root.yml
   root:
     name: shared
     add_help: false
     args:
       - name: [-v, --verbose]
         action: store_true
       - name: --config
         default: config.toml

2. Register it
--------------

.. code-block:: bash

   sigil link path/to/shared

Registration stores ``shared:/abs/path`` in ``~/.sigil/registry``. See
:doc:`../explanation/registry` for why this indirection exists.

3. Depend on and inherit it
---------------------------

.. code-block:: yaml

   # manifest.yml of the consumer
   depends:
     - shared

   # root.yml, or any other command
   root:
     name: mycli
     inherit:
       - shared

``mycli --verbose`` and ``mycli build --verbose`` both work, depending on
where you put ``inherit``. Names in ``depends`` and ``inherit`` are the
*root command name* of the shared sigil (``shared`` above), which can differ
from the manifest's ``name``.

Check it with ``sigil validate``: it resolves dependencies and tells you if a
name is not registered.

.. seealso::

   :doc:`inherit-commands` to share subcommands and scripts as well,
   :doc:`../explanation/inheritance`.
