# Changelog Options

Most options for `cz changelog` have a command line counterpart. See [changelog command line options](https://commitizen-tools.github.io/commitizen/commands/changelog/#command-line-options) for the options that can also be set on the command line.

This page lists the changelog options that are only available in the configuration file.

## `change_type_map`

Map a parsed commit type to the change type shown in the changelog.

- Type: `dict`
- Default: `None` (the map defined by the active rules is used)

pyproject.toml

```
[tool.commitizen]
change_type_map = { feats = "Feat", bugs = "Fix" }
```

## `change_type_order`

Order of the change types in each release of the changelog. All other change types are sorted alphabetically after the listed types.

- Type: `list`
- Default: `["BREAKING CHANGE", "Feat", "Fix", "Refactor", "Perf"]`

pyproject.toml

```
[tool.commitizen]
change_type_order = ["BREAKING CHANGE", "Feat", "Fix"]
```

Duplicated entries raise an `InvalidConfigurationError`.

## `changelog_format`

Changelog format used to read and write the changelog file.

- Type: `str`
- Default: `None` (detected from the changelog file extension)

See [Changelog Format](https://commitizen-tools.github.io/commitizen/config/changelog_format/index.md) for details.

## `encoding`

Character encoding used to read and write the changelog file.

- Type: `str`
- Default: `"utf-8"`

Use it when your changelog file is not encoded in UTF-8.

pyproject.toml

```
[tool.commitizen]
encoding = "utf-8"
```
