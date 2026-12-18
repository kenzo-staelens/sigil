Diagnostics
===========

Messages sigil logs through :mod:`logging` (loggers under ``sigil``), ordered
by severity: critical, error, warning, info. Debug messages are not used.

During a run
------------

.. list-table::
   :header-rows: 1
   :widths: 14 46 40

   * - Level
     - Message
     - See
   * - critical
     - ``could not load manifest, aborting``
     - :doc:`manifest`
   * - critical
     - ``missing root definition, aborting.``
     - :doc:`commands`
   * - critical
     - ``could not resolve dependency <name>``
     - :doc:`../explanation/registry`
   * - critical
     - ``Failed to resolve script dir ...``
     - :doc:`../how-to/script-dirs`
   * - critical
     - ``failed to load script "<name>"``
     - :doc:`scripts`
   * - error
     - ``failed to parse config '<key>', ignoring``
     - :doc:`commands`
   * - error
     - ``invalid argument definition``
     - :doc:`arguments`
   * - error
     - ``unable to instantiate subcommand '<name>'``
     - argparse refused the parser kwargs
   * - error
     - ``unable to attach argument ...``
     - argparse refused the argument
   * - warning
     - ``<file> [<key>] already defined, ignoring``
     - duplicate key
   * - warning
     - ``... found duplicated command [<name>] in parent command [...]``
     - sibling name clash
   * - warning
     - ``Command <key> may be orphaned``
     - :doc:`../explanation/tree-and-names`
   * - warning
     - ``inherited parser <name> was not found, ignoring.``
     - ``inherit`` without ``depends``
   * - warning
     - ``inherited subcommand '<n>' clashes with an existing subcommand ...``
     - :doc:`../explanation/inheritance`
   * - warning
     - ``last default <a> overridden with <b>``
     - :doc:`../how-to/default-subcommand`
   * - warning
     - ``parser kwarg '<k>' unsupported, ignoring``
     - :doc:`commands`
   * - warning
     - ``unable to find builtin type '<t>', ignoring key 'type'``
     - :doc:`arguments`
   * - warning
     - ``registry key <k> exists: <path> skipping``
     - :doc:`../explanation/registry`
   * - warning
     - ``Malformed registry entry`` / ``Unknown or malformed sigil path``
     - :doc:`../explanation/registry`
   * - warning
     - ``no root path declared for script loading, skipping <script>``
     - script without ``script_dir``
   * - info
     - ``<key> marked as unloaded``, ``added <k>:<path> to registry``
     - hidden by default

Added by ``sigil validate``
---------------------------

``sigil validate`` runs the same loading as a real run, so everything above
is reported too (warnings and errors count towards its exit code, info is
shown but does not). It adds these checks of its own:

.. list-table::
   :header-rows: 1
   :widths: 14 46 40

   * - Level
     - Message
     - See
   * - error
     - ``could not resolve dependency <name>, is it in the registry?``
     - :doc:`cli`
   * - warning
     - ``command <key> may be missing help text``
     - :doc:`commands`
   * - warning
     - ``script_dir "<dir>" of command "<key>" may be missing or unreachable``
     - :doc:`../how-to/script-dirs`
   * - warning
     - ``script "<s>" defined on command "<key>" not found``
     - :doc:`scripts`
   * - warning
     - ``script defined on "<key>" but no script dir defined``
     - :doc:`../how-to/script-dirs`
