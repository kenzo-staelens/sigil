Tutorial: build a task tracker
==============================

In this tutorial you build ``taskr``, a tiny task tracker with three
subcommands (``add``, ``list``, ``done``) that keep their tasks in a JSON file.
It takes about fifteen minutes and touches most of what sigil does: the
manifest, a root command, subcommands, arguments, scripts and shared state.

You need sigil installed (:doc:`installation`) and an empty directory.

1. Scaffold
-----------

.. code-block:: bash

   sigil init taskr
   cd taskr
   python main.py --help

``sigil init`` created this::

   taskr/
   ├── main.py          # the entry point you run
   ├── manifest.yml     # which files make up the command tree
   ├── yml/root.yml     # the root command
   └── scripts/root.py  # the root command's script

``main.py`` is two lines of substance: it calls
:func:`~sigil.run_from_config` with its own directory. Everything else is
configuration. Delete the generated greeting, we replace it below.

2. The root command
-------------------

The root command is the program itself. Replace ``yml/root.yml``:

.. code-block:: yaml

   root:
     name: taskr
     description: A tiny task tracker.
     script: root
     script_dir: scripts
     args:
       - name: --store
         default: ~/.taskr.json
         help: where tasks are kept

``name`` becomes the program name in ``--help``. ``script_dir`` says where
scripts live, relative to the directory holding ``manifest.yml``. Anything that
is not a sigil field (here ``description``) goes straight to
:class:`argparse.ArgumentParser`. Each ``args`` entry maps one to one onto
:meth:`~argparse.ArgumentParser.add_argument`.

Now the script. A script is a module with a ``run(args, ctx)`` function.
``args`` is argparse's namespace, ``ctx`` is a plain dict shared by every script
in a run. The root script loads the tasks once, so later scripts can use them:

.. code-block:: python

   # scripts/root.py
   import json
   from pathlib import Path

   def run(args, ctx):
       path = Path(args.store).expanduser()
       ctx["tasks"] = json.loads(path.read_text()) if path.exists() else []
       ctx["save"] = lambda: path.write_text(json.dumps(ctx["tasks"]))

The root script always runs first, then the script of the subcommand that was
chosen, then that command's subcommand, and so on. That ordering is the
backbone of sigil, see :doc:`../explanation/script-resolution`.

3. Your first subcommand
------------------------

Create ``yml/add.yml``:

.. code-block:: yaml

   add:
     name: add
     parent: root
     help: add a task
     script: add
     args:
       - name: title
         nargs: "+"
         help: what needs doing

Two things to notice. ``add`` (the top level key) and ``name: add`` are
different things: the key identifies the command inside the config so other
commands can name it as their ``parent``; ``name`` is what the user types.
And ``parent: root`` is what attaches it to the tree.

The convention used throughout these docs: ``root.yml`` holds only the root, and
every subcommand directly under it gets its own file.

Sigil only loads files listed in the manifest. Open ``manifest.yml`` and make
the include a glob so new files are picked up automatically:

.. code-block:: yaml

   manifest_version: v2
   name: taskr
   include:
     - yml/*.yml

Then ``scripts/add.py``:

.. code-block:: python

   def run(args, ctx):
       ctx["tasks"].append({"title": " ".join(args.title), "done": False})
       ctx["save"]()
       print(f"added #{len(ctx['tasks'])}")

Try it:

.. code-block:: console

   $ python main.py --store /tmp/t.json add buy milk
   added #1

4. List with a flag
-------------------

``yml/list.yml``:

.. code-block:: yaml

   list:
     name: list
     parent: root
     help: show tasks
     script: list
     args:
       - name: [--all, -a]
         action: store_true
         help: include finished tasks

``name`` may be a list when an argument has several spellings.

.. code-block:: python

   # scripts/list.py
   def run(args, ctx):
       for number, task in enumerate(ctx["tasks"], start=1):
           if task["done"] and not args.all:
               continue
           mark = "x" if task["done"] else " "
           print(f"{number:>3} [{mark}] {task['title']}")

5. Typed positionals
--------------------

``yml/done.yml``:

.. code-block:: yaml

   done:
     name: done
     parent: root
     help: finish a task
     script: done
     args:
       - name: number
         type: int
         help: task number, see `list`

``type`` accepts the name of a Python builtin (``int``, ``float``, ...),
nothing more. An unknown name is dropped with a warning.

.. code-block:: python

   # scripts/done.py
   def run(args, ctx):
       try:
           ctx["tasks"][args.number - 1]["done"] = True
       except IndexError:
           raise SystemExit(f"no task #{args.number}")
       ctx["save"]()

.. code-block:: console

   $ python main.py --store /tmp/t.json done 1
   $ python main.py --store /tmp/t.json list
   $ python main.py --store /tmp/t.json list --all
     1 [x] buy milk

6. Check your work
------------------

.. code-block:: console

   $ sigil validate .
   Validation passed successfully.
   $ sigil tree .
   taskr
   ├── add
   ├── done
   └── list

``validate`` loads the whole configuration the way a real run would and
reports structural problems (exit code 2) and things that merely look wrong
(exit code 1): missing help text, script files that do not exist, orphaned
commands. Make it a habit after editing configuration, see :doc:`../how-to/ci`.
``tree`` lists subcommands in the order the files were loaded, which for a glob
is filesystem order, not alphabetical.

Where next
----------

* Make ``list`` the default when no subcommand is given:
  :doc:`../how-to/default-subcommand`.
* Group ``--json`` and ``--csv`` so only one can be used:
  :doc:`../how-to/arguments`.
* Move ``ctx`` loading into a shared library sigil:
  :doc:`../how-to/inherit-commands`.
* Understand what just happened: :doc:`../explanation/how-it-works`.
