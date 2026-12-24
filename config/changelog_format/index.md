# Changelog Format

Format used to read and write the changelog file. For example: a changelog in `markdown` uses `CHANGELOG.md`, while a changelog in `restructuredtext` uses `CHANGELOG.rst`.

Most of the time you do not need to set this option. Commitizen detects the format automatically from the extension of the changelog file. Set `changelog_format` only when the extension does not identify the format, for example for an extension-less file name such as `CHANGELOG`.

## Supported formats

- `markdown` (`md`, `markdown`, `mkd`): [Markdown](https://commonmark.org/)
- `asciidoc` (`adoc`): [AsciiDoc](https://asciidoc.org/)
- `restructuredtext` (`rst`): [reStructuredText](https://docutils.sourceforge.io/rst.html)
- `textile` (`textile`): [Textile](https://textile-lang.com/)

**Examples**

1. Configuration file:

pyproject.toml

```
[tool.commitizen]
changelog_format = "asciidoc"
```

1. JSON and YAML configuration files also accept the setting:

.cz.json

```
{
  "commitizen": {
    "changelog_format": "asciidoc"
  }
}
```

.cz.yaml

```
commitizen:
  changelog_format: asciidoc
```

Note

`changelog_format` has no command line option. Set it in the configuration file.

## Format resolution

Commitizen resolves the format in this order:

1. The `changelog_format` setting, when set.
1. The extension of the changelog file, when it matches a supported format.

The default changelog file is `CHANGELOG.md`, which maps to `markdown`. If `changelog_format` names an unknown format, or the extension does not match a supported format, Commitizen fails with exit code `29` (`ChangelogFormatUnknown`). See [exit codes](https://commitizen-tools.github.io/commitizen/exit_codes/index.md) for details.

Tip

To add support for another format, implement a custom `changelog_format`. See [Custom Changelog Format](https://commitizen-tools.github.io/commitizen/customization/changelog_format/index.md).

## Using with `changelog_file`

`changelog_file` sets the path of the changelog file. Commitizen uses the file name to guess the format when `changelog_format` is not set.

The default name is `CHANGELOG.md`, so the `markdown` format is guessed. When you use another format, set `changelog_file` to a file name with a matching extension:

pyproject.toml

```
[tool.commitizen]
changelog_format = "asciidoc"
changelog_file = "CHANGELOG.adoc"
```

Set `changelog_format` explicitly when the file extension does not identify the format. This is required for extension-less file names such as `CHANGELOG` or `NEWS`:

pyproject.toml

```
[tool.commitizen]
changelog_format = "markdown"
changelog_file = "CHANGELOG"
```

The format also chooses the default template. An explicit `changelog_format` selects the template even when the file name has no matching extension:

| Format             | Default `changelog_file` | Default template       |
| ------------------ | ------------------------ | ---------------------- |
| `markdown`         | `CHANGELOG.md`           | `CHANGELOG.md.j2`      |
| `asciidoc`         | `CHANGELOG.adoc`         | `CHANGELOG.adoc.j2`    |
| `restructuredtext` | `CHANGELOG.rst`          | `CHANGELOG.rst.j2`     |
| `textile`          | `CHANGELOG.textile`      | `CHANGELOG.textile.j2` |

The `cz changelog` and `cz bump` commands accept `--file-name` to change the changelog file for one run.
