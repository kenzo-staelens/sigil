Upgrade notes
=============

These notes cover what you may need to change. The complete list of changes
per release is in the :doc:`../changelog`.

To 1.8
------

* **Custom datasources** must implement the new abstract ``read_includes``.
* ``read_manifest`` now returns the parsed manifest, not its ``include`` list.
  The base class implements it. Remove your override unless you need one.
* Datasources expecting a **Path** must now construct path from string

To 1.7
------

Nothing breaks for plain projects. Check these if you use the affected parts:

* **Script module names** are now ``<sigil dir>.<script dir>.<script>``
  (was ``<script dir>.<script>``). Only matters if you import sibling scripts by
  their dotted name.
* **Custom** :class:`~sigil.stages.ScriptLoader` **code**: it no longer takes a
  ``script_dir``. Construct it with ``ScriptLoader(config_root,
  script_source)``; ``get_scripts`` returns ``(config_root, script_dir,
  script)`` tuples.
* **Custom datasources** must implement ``read``; it is now abstract.
* **Exit codes**: unknown datasource exits ``2`` (was ``1``); ``sigil init`` on an
  existing target exits ``7`` (was ``0``); ``sigil validate`` treats an
  unregistered dependency as an error.
* ``script_dir`` is now honoured on every command, not only root.

New: ``depends`` / ``inherit`` with scripts, ``sigil link``, the registry.

To manifest v2 (1.6)
--------------------

The legacy manifest was a bare list of files:

.. code-block:: yaml

   - root.yml
   - sub.yml

It still loads, with a ``FutureWarning``, and will be removed. Convert it:

.. code-block:: yaml

   manifest_version: v2
   name: mycli
   include:
     - root.yml
     - sub.yml

Internal routing names changed to ``_sigil_internal_<command name>``. If a
script reads these from ``args`` directly, update them.
