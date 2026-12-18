Arguments
=========

Each entry of ``args`` is an argument, a group or a mutex group, selected by
``kind`` (default ``argument``).

``kind: argument``
------------------

.. list-table::
   :header-rows: 1

   * - Field
     - Description
   * - ``name``
     - Required. A string, or a list of strings. A name starting with ``-``
       makes an option, otherwise a positional.
   * - ``help``
     - Help text.
   * - ``required``
     - Options only. Default ``false``. Positionals are controlled by ``nargs``.
   * - ``type``
     - Name of a Python builtin (``int``, ``float``, ``str``, ``bool``, ...).
       Unknown names are removed with a warning. Non-string values are passed through
       unchanged.
   * - anything else
     - Passed to :meth:`~argparse.ArgumentParser.add_argument`: ``action``,
       ``default``, ``nargs``, ``choices``, ``metavar``, ``dest``, ...

.. code-block:: yaml

   - name: [-p, --port]
     type: int
     default: 8080
     help: port to listen on

.. note::

   ``type: bool`` follows argparse: any non-empty string is true. Use
   ``action: store_true`` for flags.

``kind: group``
---------------

Maps to :meth:`~argparse.ArgumentParser.add_argument_group`.

.. list-table::
   :header-rows: 1

   * - Field
     - Description
   * - ``args``
     - Required, non-empty list of arguments or groups.
   * - others
     - Passed to ``add_argument_group`` (``title``, ``description``).

``kind: mutex``
---------------

Maps to :meth:`~argparse.ArgumentParser.add_mutually_exclusive_group`.

.. list-table::
   :header-rows: 1

   * - Field
     - Description
   * - ``args``
     - Required, non-empty list.
   * - ``required``
     - ``true`` means exactly one of the members must be given.

Errors
------

An entry that cannot be turned into an argument (unknown ``kind``, missing
name, ...) is logged as ``invalid argument definition`` and skipped. A failure
while attaching to the parser is logged as ``unable to attach argument`` and
the rest of the command still loads.
