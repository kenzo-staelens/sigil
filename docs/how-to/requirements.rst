Generate requirements from your commands
========================================

Commands can declare the packages they need, so the dependency list follows
the command tree instead of a hand maintained file:

.. code-block:: yaml

   export:
     name: export
     parent: root
     script: export
     requirements:
       - "tabulate>=0.9"

.. code-block:: console

   $ sigil requirements . -o requirements.txt
   $ cat requirements.txt
   # export
   tabulate>=0.9

Details:

* Commands with ``load: false`` are skipped, so deprecating a command also drops
  its requirements.
* Each block is headed by the command's key.
* An existing output file asks for confirmation; ``n`` aborts.
* ``requirements`` is not enforced at runtime. It is purely input to the tool.
* Entries must be a list; anything else is reported and ignored.
* Requirements of inherited sigils are not included. Run the command on those
  too.
