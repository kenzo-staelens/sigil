Sigil
=====

Sigil builds an :mod:`argparse` command line from data. You describe the
command tree in YAML (or JSON, or anything a datasource can read), point each
command at a Python script, and sigil does the rest: parser construction,
subcommands, script loading and execution order.

The README is the five minute tour. These docs are the rest of it, organised
by what you are trying to do:

.. list-table::
   :widths: 25 75

   * - **Learn**
     - :doc:`getting-started/installation` and a step by step
       :doc:`tutorial <getting-started/tutorial>` that builds a small tool.
   * - **Do**
     - :doc:`how-to/index`: short recipes for concrete tasks, from default
       subcommands to custom datasources.
   * - **Understand**
     - :doc:`explanation/index`: how a config becomes a running command, and why
       it works that way.
   * - **Look up**
     - :doc:`reference/index`: every field, command, exit code and diagnostic.

.. toctree::
   :hidden:
   :caption: Learn

   getting-started/installation
   getting-started/tutorial

.. toctree::
   :hidden:
   :caption: How-to guides

   how-to/index

.. toctree::
   :hidden:
   :caption: Explanation

   explanation/index

.. toctree::
   :hidden:
   :caption: Reference

   reference/index

.. toctree::
   :hidden:
   :caption: Project

   changelog
