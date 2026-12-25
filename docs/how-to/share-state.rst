Pass data between scripts
=========================

All scripts of one run receive the same ``args`` namespace and the same
``ctx`` dict, in tree order (root first). Whatever an earlier script puts
there is visible to later ones.

.. code-block:: python

   # scripts/root.py: runs for every invocation
   def run(args, ctx):
       ctx["db"] = connect(args.db)

   # scripts/user_add.py: runs after root and user
   def run(args, ctx):
       ctx["db"].insert(args.name)

Prefer ``ctx`` for objects and ``args`` for derived values that belong with the
user's input. Both are mutable; scripts may also *remove* things to change what
later scripts do, for example setting ``args.dry_run = True`` after a policy
check.

To stop the run, raise :class:`SystemExit` (``raise SystemExit("message")``
exits with code 1 and prints the message). Later scripts do not run.

Clean up
--------

There is no teardown hook. If a script opens something that must close, put a
``try/finally`` around the work in the script that owns it, or register
cleanup with :mod:`atexit` in the root script.

.. seealso::

   :doc:`../explanation/script-resolution`

Clean up
--------

``run`` may return a teardown callable.

.. code-block:: python

   # scripts/root.py
   def run(args, ctx):
       ctx["db"] = db = connect(args.db)
       return db.close

Teardowns run in reverse order after all scripts have finished.

If a script raises an exception, SystemExit or KeyboardInterrupt,
already collected teardown scripts get executed
after which the original exception gets propagated.

.. warning::
    Exceptions during teardown are not handled by sigil and may leave your environment
    in a broken state.