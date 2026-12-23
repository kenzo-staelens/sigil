Use JSON or another source for the config
=========================================

Sigil reads configuration through a *datasource*. YAML (``YmlSource``) and JSON
(``JSONSource``) ship with it.

Switch to JSON
--------------

.. code-block:: python

   from pathlib import Path
   from sigil import JSONSource, run_from_config

   run_from_config(
       Path(__file__).parent,
       datasource=JSONSource,
       manifest_target="manifest.json",
   )

``manifest.json`` is the same structure as the YAML manifest:

.. code-block:: json

   {"manifest_version": "v2", "name": "mycli", "include": ["json/*.json"]}

The management tools take a global ``--datasource``:

.. code-block:: bash

   sigil --datasource JSONSource validate . --manifest manifest.json

Write your own
--------------

Subclass :class:`~sigil.DataSource` and implement three methods:

``read(root_path, filename) -> dict``
   load one file and return its content. Exit through
   :class:`~sigil.ExitCodes` on missing/unparsable input, like the built-in
   sources do.

``read_manifest(root_path, target) -> dict``
   return the parsed manifest pointed to.
   Default implemented in sigil.datasource, only replace if necessary.
   ``target`` is the ``manifest_target`` you passed to ``run_from_config``.

``read_configuration(root_path, target) -> dict``
   return the raw ``{key: command_definition}`` mapping for one entry.

``read_includes(root_path, manifest) -> list``
   return the list of configuration "files" to load, globs already expanded.
   ``manifest`` is the parsed manifest file from ``read_manifest``.


A complete in-memory source, useful for tests or generated trees:

.. code-block:: python

   from sigil import DataSource, run_from_config

   class DictSource(DataSource):
       def __init__(self, data):
           self.data = data
       def read(self, root_path, filename):
           return self.data[filename]
       def read_manifest(self, root_path, target):
           return self.data[target]
       def read_configuration(self, root_path, target):
           return self.data[target]
       def read_includes(self, root_path, manifest):
           return self.data[target]["include"]

   run_from_config(".", datasource=DictSource(CONFIG), manifest_target="manifest.yml")

``datasource`` may be a class or an instance. Sources should not validate(beyond necessary): the
:class:`~sigil.stages.Parser` handles duplicates, bad keys and unknown fields
afterwards.

.. note::

   Running registers the sigil in the :doc:`registry <../explanation/registry>`
   under its root name and config path. For purely in-memory configuration the
   path is meaningless; ignore the registry entry or never inherit from such a
   sigil.

.. seealso::

   :doc:`../reference/datasources`
