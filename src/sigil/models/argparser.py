import argparse
from typing import Any

# because setting default subommands is kind of a pain in std. argparse

class _DefaultName(str): ...

class LibArgParser(argparse.ArgumentParser):
    def set_default_subparser(
        self,
        name: str,
        args: Any | None =None,
        positional_args: int=0
    ):
        for action in self._actions:
            if not isinstance(action, argparse._SubParsersAction):
                continue
            if name in action._name_parser_map.keys():
                action.default=_DefaultName(name)

    def parse_known_args(self, args=None, namespace=None): # type: ignore
        # argparse only assigns the *name* of a default subcommand.
        # Run the parser here so its arguments, their defaults and any
        # nested default subcommand end up in the namespace as well.
        namespace, extras = super().parse_known_args(args, namespace)
        for action in self._actions:
            if not isinstance(action, argparse._SubParsersAction):
                continue
            chosen = getattr(namespace, action.dest, None)
            if not isinstance(chosen, _DefaultName):
                continue
            setattr(namespace, action.dest, str(chosen))
            sub_namespace, sub_extras = (
                action._name_parser_map[chosen].parse_known_args([])
            )
            vars(namespace).update(vars(sub_namespace))
            extras += sub_extras
        return namespace, extras
