API
===

Entry points
------------

.. autofunction:: sigil.run_from_config

.. autofunction:: sigil.entrypoint.load_from_config

Stages
------

.. autoclass:: sigil.stages.Parser
   :members:

.. autoclass:: sigil.stages.Resolver
   :members:

.. autoclass:: sigil.stages.Builder
   :members:

.. autoclass:: sigil.stages.ScriptLoader
   :members:

.. autoclass:: sigil.stages.Registry
   :members:

Models
------

.. autoclass:: sigil.models.ParserConfig
   :members: factory

.. autoclass:: sigil.models.Argument
   :members: factory

.. autoclass:: sigil.models.ArgumentGroup
   :members: factory

.. autoclass:: sigil.models.ExitCodes
   :members:
   :undoc-members:

.. autoclass:: sigil.models.SubcommandModule

Extension points
----------------

.. autoclass:: sigil.DataSource
   :members:

.. autoclass:: sigil.ScriptSource
   :members:

.. autoclass:: sigil.FilesystemScriptSource
   :members: import_module
