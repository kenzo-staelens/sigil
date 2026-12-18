Enable tab completion
=====================

Sigil calls ``argcomplete.autocomplete`` on the parser it builds when
``argcomplete`` is importable, so nothing in your configuration changes.

1. Install it: ``pip install argcomplete`` (or ``sigil-cli[completion]``).
2. Keep the marker comment near the top of your entry script. argcomplete's
   global activation looks for it:

   .. code-block:: python

      #!/usr/bin/env python3
      # PYTHON_ARGCOMPLETE_OK

3. Activate completion for your shell once:

   .. code-block:: bash

      activate-global-python-argcomplete

4. Run the script by name (an executable on ``PATH`` or an alias), and press
   :kbd:`Tab`.

``sigil init`` generates entry scripts with the marker already in place. The
``sigil`` management command is completed the same way.

Completion only sees what the argparse tree knows: subcommands, flags and
``choices``.
