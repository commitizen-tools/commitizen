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

## `changelog_use_bare_version`

Write the release titles in the changelog without the [`tag_format`](bump.md#tag_format) prefix and suffix.

- Type: `bool`
- Default: `False` (the release titles contain the tag name)

For example, with `tag_format = "v$version"`, the release title is `## 1.0.0` instead of `## v1.0.0`.

```toml title="pyproject.toml"
[tool.commitizen]
tag_format = "v$version"
changelog_use_bare_version = true
```

The incremental changelog (`cz changelog --incremental` and `cz bump --changelog`) can read both forms of release titles,
and finds the tag of a release by its version, including tags in a [`legacy_tag_formats`](bump.md#legacy_tag_formats) format.
Thus, you can enable this option on a project with an existing changelog.
If a release title contains both the version and a tag name (for example, in a compare link),
the first one is read (the last one in AsciiDoc, where link labels come last).
The value of `--unreleased-version` is used as given.
With this option, any title that contains a version (for example, `## Python 3.12.1 support`) is read as a release title.

## `encoding`

Character encoding used to read and write the changelog file.

- Type: `str`
- Default: `"utf-8"`

Use it when your changelog file is not encoded in UTF-8.

```toml title="pyproject.toml"
[tool.commitizen]
encoding = "utf-8"
```
