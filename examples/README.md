# Examples

Every example is a complete sigil: `manifest.yml`, `yml/`, `scripts/` and a `main.py` to run.
They are exercised by `tests/test_examples.py`, so they stay working.

| Example | Shows |
| --- | --- |
| [`helloworld`](helloworld) | The project `sigil init` generates, untouched. |
| [`greeter`](greeter) | The same idea made useful: positional with default, flags that do something, parser kwargs (`description`, `epilog`). |
| [`mycli`](mycli) | Subcommands and nested subcommands, an argument on a middle command, a parent script that runs before its subcommand and aborts on bad input. |
| [`arguments`](arguments) | Types, choices, `nargs`, `append`, argument groups, mutex groups, `default: true` subcommand, `load: false`, `requirements`. |
| [`ctx_pipeline`](ctx_pipeline) | Scripts passing data along the command chain via `args` and `ctx`, `known_args` and `ctx['other_args']`. |
| [`multi_script_dir`](multi_script_dir) | `script_dir` switched per command; subcommands follow their parent. |
| [`inherit_lib`](inherit_lib) + [`inherit_app`](inherit_app) | Inheritance: a library sigil with arguments, subcommands and scripts, inherited by a command that also has its own subcommands. |

## Running

```bash
python examples/greeter/main.py Ada --shout
python examples/mycli/main.py calc -v mul 2 3
python examples/mycli/main.py fileops -d . count -e .py
python examples/arguments/main.py                      # default subcommand
python examples/arguments/main.py export a b --json --tag x --tag y
python examples/ctx_pipeline/main.py --name "My App" build release --unknown
python examples/multi_script_dir/main.py sub_b deep
```

Inheritance needs the library in the registry first:

```bash
sigil link examples/inherit_lib
python examples/inherit_app/main.py tools doctor fix   # app root, lib root, lib doctor, lib fix, app tools
python examples/inherit_app/main.py tools --config x.toml hash hello
```

`sigil tree <example>` prints the command structure, `sigil validate <example>` checks it.
