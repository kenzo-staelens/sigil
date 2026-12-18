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

Outermost first, inherited before inheriting:

.. code-block:: text

   parent chain  →  inherited root script  →  inherited subcommand script
                 →  C's own script          →  C's own chosen subcommand

Example::

   lib/             → script1
     lib_a          → script2
     lib_b          → script3
   cmd/             → script4
     subcmd/        → script5   (inherit: [lib])

   $ cmd subcmd lib_a          # script4, script1, script2, script5

The inherited sigil's scripts run *before* the inheriting command's own so the
inheriting command can rely on what they prepared in ``ctx``. The subcommands
that belong to the inheriting command itself run *after* it, as usual.

Chained inheritance works: a lib may inherit another lib. Its scripts are
resolved from its own config root.

Why the ``depends`` list *and* ``inherit``
------------------------------------------

``depends`` declares what must be loaded and resolved at all, once, at the
sigil level. ``inherit`` says where it attaches. They are separate because one
dependency may attach at several places, and because a missing dependency
should fail before the tree is built. The long form of ``depends`` additionally
lets a dependency use a different datasource from the consumer.
