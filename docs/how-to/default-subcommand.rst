Run a subcommand when none is given
===================================

Set ``default: true`` on the subcommand:

.. code-block:: yaml

   status:
     name: status
     parent: root
     default: true
     script: status

``mycli`` now behaves like ``mycli status``, and the script of ``status``
runs. Only one default per parent makes sense: if two siblings both set it,
the last one wins and a warning is logged.

The default applies to subcommands of *any* command, not just the root.

It does not apply to ``--help``: ``mycli --help`` shows the usage of
``mycli`` itself, not that of the default subcommand.
