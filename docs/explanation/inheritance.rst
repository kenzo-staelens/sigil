Inheritance model
=================

Why a second mechanism
----------------------

argparse has ``parents`` to share arguments. Sigil's ``inherit`` starts there,
but a sigil is more than arguments: it has subcommands and scripts. Inheriting
only the arguments would leave scripts that rely on them behind, so ``inherit``
brings the whole sigil.

What gets attached
------------------

When command ``C`` has ``inherit: [lib]``:

* **arguments**: lib's root arguments are added to ``C`` (argparse ``parents``).
  Only the arguments: copying lib's subparsers through ``parents`` would hide
  ``C``'s own subcommands.
* **subcommands**: lib's subcommands are *merged* with ``C``'s into one set.
  On a name clash, ``C``'s own wins and a warning is logged.
* **scripts**: lib's scripts take part in the run order.

Execution order
---------------

Outermost first. At the inheriting command C, the inherited root script runs
before C's own script, and only then does the chosen subcommand run, whether
that subcommand is inherited or C's own:

.. code-block:: text

   parent chain  →  inherited root script  →  C's own script
                 →  chosen subcommand (inherited or C's own)

Example::

   lib/             → script1
     lib_a          → script2
     lib_b          → script3
   cmd/             → script4
     subcmd/        → script5   (inherit: [lib])

   $ cmd subcmd lib_a          # script4, script1, script5, script2

The inherited sigil's root script runs *before* the inheriting command's own so
the inheriting command can rely on what it prepared in ``ctx``. Subcommands,
inherited or not, run *after* the command that contains them, as usual.

Chained inheritance works: a lib may inherit another lib. Its scripts are
resolved from its own config root.

Why the ``depends`` list *and* ``inherit``
------------------------------------------

``depends`` declares what must be loaded and resolved at all, once, at the
sigil level. ``inherit`` says where it attaches. They are separate because one
dependency may attach at several places, and because a missing dependency
should fail before the tree is built. The long form of ``depends`` additionally
lets a dependency use a different datasource from the consumer.
