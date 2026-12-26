Datasources
===========

Built in
--------

``YmlSource``
   PyYAML ``SafeLoader``. Available when PyYAML is installed. PyYAML is currently a hard dependency; it
   is planned to become optional once PEP 771 (default extras) lands.

``JSONSource``
   standard library :mod:`json`.

Both resolve ``include`` globs relative to the config root, accept the legacy
list manifest (with a ``FutureWarning``). A missing manifest exits with
``FILE_NOT_FOUND`` (1) and an unparsable one with ``BAD_MANIFEST`` (4). Missing
or malformed *included* files are logged and skipped (when using the bundled datasources).

``REAL_SOURCES`` (in :mod:`sigil.datasource`) maps class names to the
concrete datasources; the names are what ``depends`` long form and
``sigil --datasource`` accept.

Interface
---------

See :class:`sigil.DataSource` in the :doc:`api`. Implementations should not
validate; sources hand back raw data and the parser deals with the rest.

.. warning::

   DataSource is not part of Sigil's public API and may change in any
   future release without notice. It is a documented extension point for
   the rare cases that need it.