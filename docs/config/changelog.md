# Changelog Options

<!-- When adding a new option, please keep the alphabetical order. -->
<!-- If there is a new configuration option that doesn't have a corresponding command line option, please add it here. -->

Most options for `cz changelog` have a command line counterpart.
See [changelog command line options](../commands/changelog.md#command-line-options) for the options that can also be set on the command line.

This page lists the changelog options that are only available in the configuration file.

## `change_type_map`

Map a parsed commit type to the change type shown in the changelog.

- Type: `dict`
- Default: `None` (the map defined by the active rules is used)

```toml title="pyproject.toml"
[tool.commitizen]
change_type_map = { feats = "Feat", bugs = "Fix" }
```

## `change_type_order`

Order of the change types in each release of the changelog.
All other change types are sorted alphabetically after the listed types.

- Type: `list`
- Default: `["BREAKING CHANGE", "Feat", "Fix", "Refactor", "Perf"]`

```toml title="pyproject.toml"
[tool.commitizen]
change_type_order = ["BREAKING CHANGE", "Feat", "Fix"]
```

Duplicated entries raise an `InvalidConfigurationError`.

## `changelog_format`

Changelog format used to read and write the changelog file.

- Type: `str`
- Default: `None` (detected from the changelog file extension)

See [Changelog Format](./changelog_format.md) for details.

## `changelog_sort_by_scope`

Sort entries by scope within each change type in each release.
The sort is alphabetical and case-sensitive.
Entries with the same scope keep their commit order.
Entries without a scope come last.

- Type: `bool`
- Default: `False`

```toml title="pyproject.toml"
[tool.commitizen]
changelog_sort_by_scope = true
```

## `encoding`

Character encoding used to read and write the changelog file.

- Type: `str`
- Default: `"utf-8"`

Use it when your changelog file is not encoded in UTF-8.

```toml title="pyproject.toml"
[tool.commitizen]
encoding = "utf-8"
```
