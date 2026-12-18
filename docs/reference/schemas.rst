JSON Schemas
============

For editor validation and completion, the repository ships:

``schemas/manifest.v2.schema.json``
   the v2 manifest.

``schemas/command.schema.json``
   definition files. ``name`` is required on commands and, for arguments, only
   when ``kind`` is ``argument`` (or omitted); groups and mutex groups require
   a non-empty ``args``.

Reference them with a comment in the YAML file:

.. code-block:: yaml

   # yaml-language-server: $schema=https://raw.githubusercontent.com/kenzo-staelens/sigil/refs/heads/main/schemas/command.schema.json

The schemas describe the structure only; sigil-level rules such as
``parent`` resolution and script existence are checked by ``sigil validate``.
``manifest.schema.json`` describes the legacy v1 manifest.
