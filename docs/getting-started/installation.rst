Installation
============

Requirements
------------

* Python 3.10 or newer
* ``pyyaml`` (installed automatically; it is expected to become an optional
  extra once `PEP 771 <https://peps.python.org/pep-0771/>`_ default extras are
  available)

Install
-------

.. code-block:: bash

   pip install sigil-cli

Extras:

``sigil-cli[completion]``
   adds ``argcomplete`` for tab completion, see :doc:`../how-to/completion`.

``sigil-cli[dev]``
   ``pytest``, ``pytest-cov`` and ``ruff``, for working on sigil itself.

Check the install
-----------------

.. code-block:: console

   $ sigil --version
   Sigil 1.8.0
   $ sigil init demo
   $ python demo/main.py --help
   usage: demo [-h]

   options:
      -h, --help  show this help message and exit

Working on sigil
----------------

Clone the repository, install with ``pip install -e .[dev,completion]`` and enable the
pre-commit hook, which runs ``ruff`` and the test suite:

.. code-block:: bash

   git config core.hooksPath .githooks
