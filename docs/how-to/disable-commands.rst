Disable or park a command
=========================

``load: false`` removes a command, and everything below it, from the tree
without deleting its definition:

.. code-block:: yaml

   legacy:
     name: legacy
     parent: root
     load: false

Use it to deprecate commands, develop behind a flag you flip in review, or for
top level objects that are not commands at all, such as YAML anchors:

.. code-block:: yaml

   shared:
     load: false
     parent: root          # without a parent sigil warns about an orphan
     args: &verbose
       - name: --verbose
         action: store_true

   build:
     name: build
     parent: root
     args: *verbose

The children of a disabled command are not reported as orphaned, sigil knows
they were removed on purpose. ``sigil requirements`` ignores disabled commands
too.
