Keep scripts in more than one directory
=======================================

``script_dir`` can be set on any command, relative to the config root. A
command uses its own ``script_dir`` or that of the closest ancestor that sets
one:

.. code-block:: yaml

   root:
     name: mycli
     script_dir: scripts

   admin:
     name: admin
     parent: root
     script_dir: admin_scripts     # admin and everything below it
     script: admin

   admin_users:
     name: users
     parent: admin
     script: users                 # found in admin_scripts/

Typical uses: split a large CLI by area, keep optional modules outside the
default package, or vendor a team's scripts separately.

Rules worth knowing:

* A command with a ``script`` but no resolvable ``script_dir`` exits with
  ``MISSING_SCRIPT`` (9). ``sigil validate`` reports it first.
* A ``script_dir`` is never carried across sigils: an
  :doc:`inherited <inherit-commands>` sigil always uses its own.
