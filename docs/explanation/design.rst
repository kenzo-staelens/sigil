Design notes
============

Data, not decorators
--------------------

Click and Typer define commands in Python. Sigil defines them as data and
keeps the Python for behaviour. The consequences, good and bad:

* The command surface can be generated, merged from several files, linted and
  diffed (``sigil validate``, ``sigil tree``) without importing your code.
* Subcommand modules are loaded only when selected, so start-up time does not
  grow with the number of commands you have.
* Config files can be owned by people who do not write Python.
* Out of the box you give up type-hint driven arguments (``type:`` is builtin
  names only) and the large plugin ecosystems of the alternatives. Nothing stops
  you from typing ``ctx`` yourself in scripts (for example with a
  :class:`~typing.TypedDict`) to get more than a plain ``dict``.

Stay close to argparse
----------------------

An argument definition *is* an ``add_argument`` call with ``name`` standing in for
the positional arguments. There is no second vocabulary: if argparse can do it,
a sigil can. The sigil-specific fields (``parent``, ``script``, ``script_dir``,
``default``, ``load``, ``inherit``, ``known_args``, ``requirements``) are
deliberately few and are always about structure, never about parsing.

Tolerance over strictness
-------------------------

When something is wrong sigil prefers to *log and continue* whenever the result
is still meaningful: a command that fails to parse is dropped, a sibling
duplicate is ignored, an inherited subcommand that clashes with an own one
loses. Only conditions that make a run meaningless exit: no manifest, no root,
unresolvable dependency, script that cannot be loaded.

``sigil validate`` is the other half of this: it turns the logged warnings into
a result you can check in CI.

Fail early on scripts
---------------------

Scripts run in sequence and can modify what later ones see. A script that fails
to load therefore *stops* the run instead of being skipped: continuing would
leave the environment in a state nobody designed for.

Pluggable at the edges
----------------------

Two seams exist because people asked for them: where configuration comes from
(:doc:`datasources <../reference/datasources>`) and where scripts come from
(:class:`~sigil.ScriptSource`). Everything between is fixed on purpose.
