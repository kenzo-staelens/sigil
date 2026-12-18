Add (nested) subcommands
========================

Create a file in ``yml/`` (already picked up when the manifest includes
``yml/*.yml``) and point ``parent`` at the *key* of the command it hangs under:

.. code-block:: yaml

   # yml/remote.yml
   remote:
     name: remote
     parent: root
     help: manage remotes
     script: remote

   remote_add:
     name: add
     parent: remote
     help: add a remote
     script: remote_add
     args:
       - name: url

This gives ``mycli remote add <url>``. Note the keys (``remote``,
``remote_add``) versus the names (``remote``, ``add``): keys only need to be
unique across your files, names only need to be unique among siblings.

Scripts run outermost first, so ``remote.py`` runs before ``remote_add.py``.
A command with subcommands but no script is fine; a command with subcommands
that is run *without* choosing one prints its help and exits ``8`` (``BAD_COMMAND``), no script runs.
Use :doc:`default-subcommand` to avoid that.

Layout convention used in the examples: one file per subcommand directly under
root, with that command's nested children in the same file.

.. seealso::

   :doc:`../reference/commands`, :doc:`../explanation/tree-and-names`
