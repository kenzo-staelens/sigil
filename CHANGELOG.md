# Changelog

## [1.8.0] - unreleased

### Added

- Registry now accepts environment variable SIGIL_REGISTRY_PATH instead of defaulting to ~/.sigil/registry
  still defaults to ~/.sigil/registry if SIGIL_REGISTRY_PATH cannot be resolved
- Made custom datasources resolvable via init_subclasses rather than run_from_config only
- Allowed non-builtin types for arguments if the datasource can properly convert them
- Added optional teardown hooks to runnable scripts
- Added compose-docs devtool to locally host documentation
- Added support for dest on commands such that subcommands with the same name as parent correctly run scripts
  scripts wanting access to that renamed command may access them with `_sigil_internal_%s_%s` % (name, dest)
- Added --manifest arguments to link, requirements and tree

### Changed

- Script loader now fails before running scripts when relevant scripts would cause an error upon import
- DataSource.read_manifest now returns the parsed manifest instead of it's `include` key
  and is implemented as method on the DataSource class itself
- DataSource implements a new read_includes abstract method to resolve included sources
- Improved handling of malformed included files. Bundled datasources now skip those files instead of exiting.
- `sigil init` now creates an empty project instead of an example project

Update any custom datasources you have in accordance with these updates

### Fixed

- Added extra sanitization to several classes of malfored sources
- Fixed a bug where root arguments were not error-handled correctly
- Moved path resolution from parser to DataSource such that non-filesystem paths don't cause errors
- Fixed version and help actions from incorrectly reported as invalid argument
- Fixed a bug where unloaded subparser's keys were used instead of name
- Fixed aliased names not running scripts
- Fixed an error when attempting to write registry without permissions
- Fixed an error when a default subcommand with required (defaulted) arguments
  was invoked implicitly
- Fixed a bug/incorrect implementation of script execution order
- Fixed another bug where relative imports were not working when the imported module
  is not in sys.modules

## [1.7.1] - 21/12/2026

### Added

- makefile and compose for running test matrix locally

### Fixed

- Fixed type annotations
- Fixed internal abstract vs implementation signature names
- Fixed missing .tpl files in built wheels
- Other minor fixes to pyproject toml

## [1.7.0] - 20/12/2026

### Added

- Added support for argparse-style parent parsers and related sigil registry
- Added a command (`sigil link`, `sigil unlink`) to manually (un)link commands to the registry
- Added v2 manifest schema
- Added `depends` to the manifest, with an optional long form to read a dependency with another datasource
- Added script routing for inherited sigils
- Added merging of inherited and own subcommands, a command can now inherit a sigil with
  subcommands and define subcommands of its own
- Added `script_dir` on any command (not only root), subcommands follow the closest ancestor
- Added `sigil validate` support for dependencies and per-command `script_dir`
- Added more examples with an index, covered by `tests/test_examples.py`
- Added ruff pre-commit hook

### Changed

- Script modules are now named `<sigil dir>.<script dir>.<script>` (was `<script dir>.<script>`)
  so that scripts of different sigils don't overwrite each other
- `ScriptLoader` no longer takes a `script_dir` (`ScriptLoader(config_root, script_source)`),
  and `get_scripts` returns `(config_root, script_dir, script)` tuples
  (update if you call these in custom code)
- `DataSource.read` is now abstract, custom datasources must implement it
- Exit codes:
  - Exit codes now have a documented meaning
  - an unknown datasource now exits with `MISSING_DATASOURCE` (2, was 1) and
  - `sigil init` on an existing target exits with `NAME_EXISTS` (7, was 0)
  - `sigil validate` reports an unregistered dependency as an error (exit code 2)

## [1.6.0] - 21/10/2026

### Changed

- renamed internal routing of subcommands to `_sigil_internal_%s` from raw command name
  to accomodate cases where command group and argument share a name
- Updated manifest to version 2 format (pre 1.6.0 format still supported with warning)
- Code cleanup

### Added

- Added pre-commit hooks to repo
- Add target directory option to sigil init (default to '.')

### Fixed

- Fixed an error that occured when `__future__.annotations` was combined with dataclasses

## [1.5.6] - 02/10/2026

### Added

- Fixed another bug where mutexgroups stopped working

## [1.5.5] - 02/10/2026

### Added

- Added `--manifest` option to `sigil validate` to validate projects with a
  manifest not named `manifest.yml`
- Added autocomplete to sigil tools (if argcomplete installed)

### Changed

- YmlSource and JSONSource now abort with exit code 1 when a configuration or
  manifest file is missing or malformed, instead of skipping it
  (update if you rely on the previous behaviour in custom code)
- `sigil` cli tools now exit with code 1 (was 0) when an unknown datasource is given
- Renamed/fixed `sigil requirements --out` to `--outfile` (`-o` unchanged)

### Fixed

- Fixed `sigil requirements` crashing with an `AttributeError`
- Fixed `from sigil.models import *` raising a `TypeError`
- Fixed explicit `kind: argument` on an argument raising a `TypeError` in argparse
- Fixed the argument error message in the builder crashing for argument groups
- Fixed dates on previous changelogs

## [1.5.4] - 02/10/2026

### Added

- Added support for sigil cli tools to use other datasources than default YmlSource
- Added proper cli_tools autodiscovery
- Added support for injecting custom datasources into cli tools via
  `sigil.datasource.REAL_SOURCES: str[dict, type[DataSource]]`

### Fixed

- Fixed documentation drift in README
- Fixed import errors when default yaml(/ymlsource) missing

## [1.5.3] - 03/08/2026

### Added

- Added an extra warning and validation filter for sibling commands with identical name parameters

## [1.5.2] - 03/08/2026

### Added

- Added Support for different script sources, defaults to FileSystem

### Changed

- Cleaned up cli tools internal code
- new optional parameter in run_from_config (non breaking change)

## [1.5.1] - 03/08/2026

### Added

- Added JSONSource support

### Changed

- Moved glob support into datasources (helper file) instead of
  parser to include support for non filesystem-based datasources
- Changed datasource signatures to `def ...(self, root_path: Path, target: Any)`
  (update if you have a custom datasources)

### Planned

- PEP 771 to allow installing sigil-cli[] removing currently required pyyaml dependency

## [1.5.0] - 27/07/2026

### Added

- Added glob support for manifest

## [1.4.2] - 27/07/2026

### Added

- Added support for relative imports in scripts previously not working.
- Added support for stateful datasource classes (type annotation)

### Fixed

- Added missing argcomplete markers in examples and `sigil init` project

## [1.4.1] - 25/07/2026

### Fixed

- Fixed a bug where datasource wasn't being respected and always reverted to yaml
- Fixed README referring to an old parameter name

## [1.4.0] - 24/07/2026

### Changed

- Refactored old YamlLoader into Parser and Datasources for better integration of future datasources.
  This way custom data sources no longer need to manually convert to internal representation.

## [1.3.0] - 24/07/2026

### Added

- Added proper exit codes and "exited with x errors and y warnings" to validator
- `sigil validate` now outputs a validation success message instead of silently exiting.
- Added an info level log message for `load: false` entries
- Added a `sigil tree` command to print out the overall command structure of a sigil.

### Changed

- Renamed `load_ignore` (default false) to `load` (default true) to have a more sensible name.
- Updated validation such that intentionally unloaded trees don't cause orphan warnings.
- Added exception handling to argparse instantiation such that malformed parameters
  still has partial availability instead of erroring.

### Fixed

- Fixed error handling for missing name parameters on commands, now logs and continues instead of raising an error.

## [1.2.0] - 22/07/2026

### Added

- `sigil validate` command to run basic validation on a sigil.
  Useful for catching schema errors early in development or CI
  without running the actual commands.
- `sigil --version` added.
- This changelog file, retroactively documenting all prior releases.
- Added a toggle for `parse_args`/`parse_known_args` (default `parse_args`)

### Fixed

- Several internal type annotations corrected for improved static analysis.
- Fixed missing keys in the json-schema.

### Changed

- Updated the README documentation.
- Improved logging for subcommands that are actively unloaded via
  `load_ignore: true`. A clear log message now indicates intentional skipping,
  reducing diagnostic guesswork.

## [1.1.1]

### Fixed

- `sigil init` no longer generates a YAML file with a leftover hardcoded name.

## [1.1.0]

### Added

- `sigil init` command that generates a minimal “Hello, World!” example script.
  Running `sigil init` scaffolds a working file
  to help new users get started immediately.

## [1.0.0]

### Added

- **Argument groups & mutex groups** – full support for
  `add_argument_group()` and `add_mutually_exclusive_group()`.
- **Primitive argument types** – arguments can now be declared using plain
  Python types (`str`, `int`, `float`, `bool`). The type converter is
  automatically inferred, removing the need to pass an explicit `type=`
  callable for common cases.
- **Extended parser configuration** – additional parser‑level options
  (`description`, `epilog`, `formatter_class`, `add_help`, etc.) are now
  exposed.

### Fixed

- `store_true` / `store_false` arguments no longer incorrectly have a
  `default` of `None`. The default now correctly defaults to the opposite
  boolean value, as in standard `argparse`.

## [0.1.0]

### Added

- Initial release.
- Supports basic argument definition, subparsers, and all built‑in actions
  (`store`, `store_const`, `store_true`, `store_false`, `append`,
  `append_const`, `count`, `help`, `version`, `extend`).
- *Not yet implemented:* automatic type inference (primitive types),
  argument groups, and mutex groups.
  