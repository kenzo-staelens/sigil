Script contract
===============

A script is a Python module with:

.. code-block:: python

   def run(args: argparse.Namespace, ctx: dict[str, Any]) -> Callable[[], Any] | None: ...

``args``
   the namespace from :mod:`argparse`, shared by all scripts of the run. Also
   holds ``_sigil_internal_<name>`` or ``_sigil_internal_<name>_<dest>`` keys.

``ctx``
   a plain dict created empty per run, containing ``other_args`` (list of
   unrecognised arguments) only when the root has ``known_args: true``.

Scripts run outermost command first, see :doc:`../explanation/script-resolution`
and :doc:`../explanation/inheritance`. The return value is used as a teardown hook.

Loading
-------

With the default :class:`~sigil.FilesystemScriptSource`:

* file: ``<config root>/<script_dir>/<script>.py``
* module name: ``<sigil dir name>.<script dir path with dots>.<script>``
* ``<script_dir>`` and the config root are inserted at the front of
  ``sys.path`` (once)

Failure to import exits with ``MISSING_SCRIPT`` (9). Exceptions in ``run``
are logged, collected teardown hooks run in reverse order, then the exception
propagates.

:class:`~sigil.models.SubcommandModule` is the typing stub for a loaded script.
