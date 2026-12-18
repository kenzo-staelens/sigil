Manifest
========

``manifest.yml`` (name configurable through ``manifest_target`` /
``--manifest``) lists the files that make up a sigil and the sigils it needs.

.. code-block:: yaml

   manifest_version: v2
   name: mycli
   description: "My awesome CLI."
   version: "1.0.0"
   author: "me"
   license: MIT
   include:
     - yml/*.yml
   depends:
     - shared
     - {name: other, datasource: JSONSource}

.. list-table::
   :header-rows: 1
   :widths: 20 12 68

   * - Field
     - Required
     - Description
   * - ``manifest_version``
     - recommended
     - ``v2`` for this layout.
   * - ``name``
     - yes (schema)
     - Name of the project. Metadata only; the registry uses the *root command's*
       name.
   * - ``description``, ``author``, ``license``
     - no
     - Metadata.
   * - ``version``
     - recommended
     - Version of your sigil.
   * - ``include``
     - yes
     - List of definition files relative to the manifest. Globs allowed
       (``yml/*.yml``, ``*/*.yml``). Order is the order commands are
       registered in.
   * - ``depends``
     - no
     - Names of sigils that must be resolvable in the registry. Each entry is a
       string, or ``{name, datasource}`` where ``datasource`` is a class name
       (``YmlSource``, ``JSONSource``). Default: ``[]``.

At runtime only ``include`` and ``depends`` are read.

Legacy format
-------------

A manifest that is a bare list of files is read as ``include`` and emits a
``FutureWarning`` (deprecated since 1.6.0).

Files
-----

Each included file is a mapping of *key* to command definition. The key
``root`` is required exactly once across all files. Duplicate keys across files
are ignored with a warning (first wins).
