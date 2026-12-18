Choose, repeat, group and constrain arguments
=============================================

Every key besides ``name`` and ``help`` is passed to
:meth:`~argparse.ArgumentParser.add_argument`, so anything argparse does, you
can do in YAML.

Fixed choices and defaults
--------------------------

.. code-block:: yaml

   - name: --level
     choices: [low, high]
     default: low

Repeatable options and many values
----------------------------------

.. code-block:: yaml

   - name: --tag
     action: append        # --tag a --tag b  ->  ['a', 'b']
   - name: sources
     nargs: "+"            # one or more positionals

Typed values
------------

.. code-block:: yaml

   - name: --retries
     type: int
     default: 3

``type`` accepts the name of a Python builtin only (``int``, ``float``,
``str``, ...). Anything else is dropped and a warning is logged. For anything
fancier, take the value as a string and convert it in the script.

Required options
----------------

Options (names starting with ``-``) are optional unless you set ``required:
true``. Positionals are required unless you give ``nargs: "?"`` or ``"*"``.

Help sections
-------------

.. code-block:: yaml

   - kind: group
     title: output options
     args:
       - name: --out
         default: "-"

``group`` accepts the keyword arguments of
:meth:`~argparse.ArgumentParser.add_argument_group`.

At most one of several flags
----------------------------

.. code-block:: yaml

   - kind: mutex
     required: true        # exactly one instead of at most one
     args:
       - name: --json
         action: store_true
       - name: --csv
         action: store_true

Groups can be nested; which nestings work is up to :mod:`argparse`, and
invalid ones are logged as an error when the parser is built.

Several spellings
-----------------

.. code-block:: yaml

   - name: [-v, --verbose]
     action: store_true

.. seealso::

   :doc:`../reference/arguments`
