import argparse

from sigil import Builder, Parser, Resolver

from .util import get_datasource, registers


# adapted from https://stackoverflow.com/questions/78166654/how-can-i-print-the-tree-structure-of-subparsers-of-an-argparse-parser-in-python/78246362#78246362
def parser_tree(
        parser: argparse.ArgumentParser,
        start: str = "",
        down: str = "│   ",
        leaf: tuple = ("├── ", "└── ")
    ) -> str:
    out = f"{parser.prog or 'root'}\n" if not start else ""
    subparsers_actions = [
        action for action in parser._actions
        if isinstance(action, argparse._SubParsersAction)
    ]

    for subparsers_action in subparsers_actions:
        choices = list(subparsers_action.choices.items())
        for idx, (choice, subparser) in enumerate(choices):
            is_last = (idx == len(choices) - 1)
            # Prefix for this line: current indentation + branch symbol
            prefix = start + leaf[is_last]
            # Next indentation: if this is the last child, we stop vertical bars;
            # otherwise continue
            next_start = start + (down if not is_last else " " * len(down))
            # Recurse and append
            child_tree = parser_tree(subparser, next_start, down, leaf)
            out += prefix + choice + "\n"
            out += child_tree
    return out


def display_project(projectroot, datasource_name='YmlSource', manifest='manifest.yml'):
    datasource = get_datasource(datasource_name)
    parser = Parser(datasource)
    manifest = parser.get_manifest(projectroot, manifest)
    raw = parser.load(projectroot, manifest)
    # inherited subcommands are part of the tree
    depends = parser.get_dependencies(manifest)
    dependencies = Resolver.load_dependencies(depends, datasource) if depends else {}
    resolved = Resolver.resolve_inheritance(raw, dependencies)
    print(parser_tree(Builder.build(resolved)))


@registers('tree', 'display the command structure of a sigil.')
def add_sigil_tree(command: argparse.ArgumentParser):
    command.add_argument(
        'path',
        help="project to validate, default '.'",
        nargs='?',
        default='.',
    )
    command.add_argument(
        '--manifest',
        help="manifest filename, default 'manifest.yml'",
        default='manifest.yml'
    )
    return lambda args: display_project(args.path, args.datasource, args.manifest)
