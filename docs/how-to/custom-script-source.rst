Load scripts from somewhere else
================================

By default commands point to ``.py`` files on disk. A *script source* decides
how ``script: name`` becomes a module. Replace it to load scripts from a zip,
an installed package, a database or memory.

.. code-block:: python

   import types
   from sigil import ScriptSource, run_from_config

   class MemoryScripts(ScriptSource):
       def import_module(self, config_root, script_dir, module_name):
           module = types.ModuleType(module_name)
           module.run = lambda args, ctx: print("hello", args.who)
           return module

   run_from_config(config_root, script_source=MemoryScripts)

``import_module`` receives the config root of the sigil that owns the command,
the effective ``script_dir`` and the ``script``
value. Return an object with a ``run(args, ctx)`` callable, or ``None`` to skip
the script (a warning is up to you). Raising is treated as a failed load: sigil
logs it and exits with ``MISSING_SCRIPT`` (9).

``script_source`` may be a class (instantiated without arguments) or an
instance.

The default, :class:`~sigil.FilesystemScriptSource`, inserts the script
directory and the config root into ``sys.path`` and names modules
``<sigil dir>.<script dir>.<script>``, which is what keeps scripts of
inherited sigils from colliding. See
:doc:`../explanation/script-resolution`.
