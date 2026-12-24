The registry
============

Inheriting needs to find another sigil by name, not by path, so that the
consumer does not hard-code where someone checked out a shared sigil. The
registry is that lookup: a text file ``~/.sigil/registry`` with one
``<root name>:<absolute path>`` entry per line.

Location
--------
 
The default is ``~/.sigil/registry``. Set ``SIGIL_REGISTRY_PATH`` to use a
different file.
 
.. code-block:: bash
 
   export SIGIL_REGISTRY_PATH=/tmp/sigil/registry
 
The file and any missing parent directories are created on first use, so the
location must be writable. An empty or invalid value falls back to the default.


How entries appear
------------------

* ``sigil link <path>`` adds one explicitly.
* Running any sigil adds itself (this is why ``sigil validate`` and tests touch
  your home directory).

How entries are used
--------------------

``depends`` names are looked up here. Missing entries exit with
``MISSING_DEPENDENCY`` (6). Entries whose path no longer exists are ignored
with a warning, and malformed lines are skipped.

Conflicts
---------

The key is the *root command name*. Two checkouts with the same root name
collide: the first registered wins and later ones are logged and skipped. To
replace an entry, run ``sigil unlink <name>`` and then ``sigil link <path>``.

Scope
-----

The registry is per user, not per project. It is a convenience for local
development, so for CI or deployment make sure ``sigil link`` runs for every
dependency before validation or execution (see :doc:`../how-to/ci`).
