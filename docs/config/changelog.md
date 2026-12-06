# Changelog Options

<!-- When adding a new option, please keep the alphabetical order. -->
<!-- If there is a new configuration option that doesn't have a corresponding command line option, please add it here. -->

As for now, most of the options that are used by `cz changelog` command can correlate to a command line option.

See [changelog command line options](../commands/changelog.md#command-line-options) for more details.

The options below have no command line option.

## `changelog_use_bare_version`

When set to `true`, the release titles in the changelog contain the version without the [`tag_format`](bump.md#tag_format) prefix and suffix.
Defaults to `false`: the release titles contain the tag name.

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
