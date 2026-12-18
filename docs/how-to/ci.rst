Validate your CLI in CI
=======================

``sigil validate`` loads the project exactly as a run would, collects every
log message of level warning or higher from sigil, and summarises:

.. list-table::
   :header-rows: 1

   * - Exit code
     - Meaning
   * - 0
     - nothing to report
   * - 1
     - warnings only (missing help, orphans, clashes, missing scripts, ...)
   * - 2
     - at least one error (bad manifest, unresolved dependency, broken
       argument definition)

Fail the build on any warning:

.. code-block:: yaml

   # .github/workflows/validate.yml
   - run: pip install sigil-cli
   - run: sigil link path/to/shared   # only if you inherit other sigils
   - run: sigil validate .

To allow warnings but fail on errors:

.. code-block:: bash

   sigil validate . || [ $? -eq 1 ]

Dependencies must be registered on the CI machine (``sigil link``) before
``validate`` can resolve them.

Pair it with ``sigil tree .`` in review: the printed tree is a compact diff of
what changed in the command surface.

Use ``--manifest`` and ``--datasource`` when you do not use the defaults.
