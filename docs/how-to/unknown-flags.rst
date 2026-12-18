Accept flags you did not declare
================================

Set ``known_args: true`` on the root command. Sigil then parses with
:meth:`~argparse.ArgumentParser.parse_known_args` and puts everything argparse
did not recognise in ``ctx['other_args']``:

.. code-block:: yaml

   root:
     name: wrapper
     known_args: true
     script: root
     script_dir: scripts

.. code-block:: python

   import subprocess

   def run(args, ctx):
       subprocess.run(["tool", *ctx["other_args"]])

Use it for thin wrappers around another tool. The trade-off is that typos are
no longer rejected by argparse; validate in the script if that matters.
Only the root's ``known_args`` is read.
