## About

Generates a changelog following the committing rules established.

When changelog generation is triggered by `cz bump --allow-no-commit` (with `--changelog` or `update_changelog_on_bump = true`), Commitizen still creates a release entry even when no commits are found in the selected revision range.

Tip

To create the changelog automatically on bump, add the setting [update_changelog_on_bump](https://commitizen-tools.github.io/commitizen/config/bump/#update_changelog_on_bump)

```
[tool.commitizen]
update_changelog_on_bump = true
```

## Usage

## Examples

```
# Generate full changelog
cz changelog

# Or use the alias
cz ch

# Get the changelog for the given version
cz changelog 0.3.0 --dry-run

# Get the changelog for the given version range
cz changelog 0.3.0..0.4.0 --dry-run
```

## Constraints

Changelog generation supports these formats: `markdown` (default), `asciidoc`, `restructuredtext`, and `textile`. Commitizen detects the format from the extension of the changelog file, or from the [`changelog_format`](https://commitizen-tools.github.io/commitizen/config/changelog_format/index.md) setting.

## Description

These are the variables used by the changelog generator.

```
# <version> (<date>)

## <change_type>

- **<scope>**: <message>
```

Creates a full block like above per version found in the tags, and a list of the commits found. The `change_type` and `scope` are optional and don't need to be provided, but if your regex parses them, they will be rendered.

The format followed by the changelog is from [keep a changelog](https://keepachangelog.com/) and the following variables are expected:

| Variable      | Description                                                                                    | Source         |
| ------------- | ---------------------------------------------------------------------------------------------- | -------------- |
| `version`     | Version number which should follow [semver](https://semver.org/)                               | `tags`         |
| `date`        | Date when the tag was created                                                                  | `tags`         |
| `change_type` | The group where the commit belongs to, this is optional. Example: fix                          | `commit regex` |
| `message`     | Information extracted from the commit message                                                  | `commit regex` |
| `scope`       | Contextual information. Should be parsed using the regex from the message, it will be **bold** | `commit regex` |
| `breaking`    | Whether it is a breaking change or not                                                         | `commit regex` |

Note

`message` is the only variable required to be parsed by the regex.

## Command line options

### `--dry-run`

Show the generated changelog in the standard output instead of writing the file. The command exits with the expected-exit code (`0` by default, see [exit codes](https://commitizen-tools.github.io/commitizen/exit_codes/index.md)).

```
cz changelog --dry-run
```

### `--extra` / `-e`

Provide your own changelog extra variables by using the `extras` setting or the `--extra/-e` parameter. Repeat the flag for more than one variable.

```
cz changelog --extra key=value -e short="quoted value"
```

This value can be set in the configuration file with the key `extras` under `tool.commitizen`.

pyproject.toml

```
[tool.commitizen]
extras = { key = "value" }
```

### `--export-template`

Write the changelog template to the given file instead of rendering the changelog. Use it to start a custom template from the template in use.

```
cz changelog --export-template="path/to/my_template.j2"
```

### `--file-name`

Specify the name of the output file. Commitizen detects the changelog format from the file extension. See [Changelog Format](https://commitizen-tools.github.io/commitizen/config/changelog_format/index.md).

```
cz changelog --file-name="CHANGES.md"
```

This value can be updated in the configuration file with the key `changelog_file` under `tool.commitizen`.

```
[tool.commitizen]
# ...
changelog_file = "CHANGES.md"
```

### `--incremental`

Build from the latest version found in changelog.

Benefits:

- Useful if you have an existing changelog and want to use commitizen to extend it.
- Update unreleased area
- Allows users to manually edit the changelog without it being completely rewritten.

```
cz changelog --incremental
```

This flag can be set in the configuration file with the key `changelog_incremental` under `tool.commitizen`.

```
[tool.commitizen]
# ...
changelog_incremental = true
```

### `--merge-prerelease`

Collects changes from prereleases into the next non-prerelease version. If you have a prerelease version followed by a normal release, the changelog will show the prerelease changes as part of the normal release. If not set, prereleases will be included as separate entries in the changelog.

```
cz changelog --merge-prerelease
```

This flag can be set in the configuration file with the key `changelog_merge_prerelease` under `tool.commitizen`

```
[tool.commitizen]
# ...
changelog_merge_prerelease = true
```

### `--start-rev`

Start from a given git rev to generate the changelog. Commits before that rev will not be considered. This is especially useful for long-running projects adopting conventional commits, where old commit messages might fail to be parsed for changelog generation.

```
cz changelog --start-rev="v0.2.0"
```

This value can be set in the configuration file with the key `changelog_start_rev` under `tool.commitizen`

```
[tool.commitizen]
# ...
changelog_start_rev = "v0.2.0"
```

### `rev_range`

Generate the changelog for the given version or version range. Do not combine it with `--incremental`.

```
cz changelog 0.3.0
cz changelog 0.3.0..0.4.0
```

### `--tag-format`

Use the given tag format for this run instead of the `tag_format` setting. Wrap the value in simple quotes. See [`tag_format`](https://commitizen-tools.github.io/commitizen/config/bump/#tag_format) for the syntax.

```
cz changelog --tag-format='v$version'
```

### `--template`

Provide your own changelog Jinja template by using the `template` setting or the `--template` parameter.

```
cz changelog --template="path/to/template.j2"
```

This value can be set in the configuration file with the key `template` under `tool.commitizen`.

pyproject.toml

```
[tool.commitizen]
template = "path/to/template.j2"
```

### `--unreleased-version`

There is usually a chicken-and-egg situation when automatically bumping the version and creating the changelog:

- If you bump the version first, you have no changelog yet, and it won't be included in the release of the created version.
- If you create the changelog before bumping the version, you usually don't have the latest tag, and the *Unreleased* title appears.

By using `--unreleased-version`, you can prevent this situation.

Before bumping you can run:

```
cz changelog --unreleased-version="v1.0.0"
```

Remember to use the tag format instead of the raw version number.

For example, if your tag format includes a `v` prefix (e.g., `v1.0.0`), use that format. If your tag is the same as the raw version (e.g., `1.0.0`), use the raw version.

Alternatively, you can directly bump the version and create the changelog by running:

```
cz bump --changelog
```

### `--version-scheme`

Choose the version scheme for this run instead of the `version_scheme` setting. See [Version Scheme](https://commitizen-tools.github.io/commitizen/config/version_scheme/index.md) for the available schemes.

```
cz changelog --version-scheme=semver2
```

## Hooks

Supported hook methods:

- Per parsed message: Useful to add links to commits or issues
- End of changelog generation: Useful to send Slack or chat messages, or notify another department

Read more about hooks in the [customization page](https://commitizen-tools.github.io/commitizen/customization/config_file/index.md)
