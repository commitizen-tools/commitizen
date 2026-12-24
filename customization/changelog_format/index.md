# Changelog Format

Changelog formats are the mechanism by which Commitizen writes and reads changelog files in a given markup language.

Like for example, generating `CHANGELOG.md` in Markdown or `CHANGELOG.rst` in reStructuredText. You can write your own changelog format and publish it to `pypi` so other can use it.

If you publish your format, send a PR to update [third party plugins](https://commitizen-tools.github.io/commitizen/third-party-plugins/about/index.md).

## Using the Template

You can create your own changelog format by using our template and following the steps.

```
uvx copier copy gh:commitizen-tools/commitizen_cz_template <project_name>
```

See [commitizen_cz_template](https://github.com/commitizen-tools/commitizen_cz_template) for details.

## Creating Custom Changelog Formats

If none of the built-in formats meet your needs, you can create a custom changelog format by extending the `BaseFormat` base class and registering it as a plugin.

A changelog format provides:

- The file extension that maps a changelog file to the format
- The template name used to render the changelog
- The logic to read the changelog and extract its metadata

Commitizen uses the format to:

- Resolve the format from `changelog_format` or from the changelog file extension
- Pick the template used to render the changelog
- Find the latest version and the unreleased section in incremental mode

### Step 1: Create Your Format Class

Create a Python file (e.g., `my_format.py`) that extends `BaseFormat`:

my_format.py

```
import re
from typing import TYPE_CHECKING

from commitizen.changelog_formats.base import BaseFormat

if TYPE_CHECKING:
    from commitizen.tags import VersionTag


class MyFormat(BaseFormat):
    """
    Custom changelog format for a plain text markup.

    Section titles look like `== 1.0.0 ==`.
    """

    extension = "txt"

    alternative_extensions = {"text"}

    RE_TITLE = re.compile(r"^(?P<level>=+) (?P<title>.*)$")

    def parse_version_from_title(self, line: str) -> VersionTag | None:
        """Extract a version from a title line, if any."""
        m = self.RE_TITLE.match(line)
        if not m:
            return None
        return self.tag_rules.search_version(m.group("title"))

    def parse_title_level(self, line: str) -> int | None:
        """Return the title level of a line, if any."""
        m = self.RE_TITLE.match(line)
        if not m:
            return None
        return len(m.group("level"))
```

`BaseFormat` reads the file line by line and calls `parse_version_from_title()` and `parse_title_level()` to build the metadata. Override `get_metadata_from_file()` only when the format needs a different parsing algorithm, as reStructuredText does.

### Step 2: Register as an Entry Point

Register your format using the `commitizen.changelog_format` entry point. You can do this in your `pyproject.toml`:

pyproject.toml

```
[project]
name = "my-commitizen-format"
version = "0.1.0"
dependencies = ["commitizen"]

[project.entry-points."commitizen.changelog_format"]
my-format = "my_format:MyFormat"
```

### Step 3: Install and Use

1. Install your format package:

1. Once your custom Commitizen format is packaged and published (for example, to PyPI), install it like any standard Python package:

   ```
   pip install my-commitizen-format
   ```

1. If you want to use the format directly from the current project source (during development), install it in editable mode ([See pip documentation](https://pip.pypa.io/en/stable/cli/pip_install/#cmdoption-e)):

   ```
   pip install -e .
   ```

1. Configure Commitizen to use your format:

```
[tool.commitizen]
changelog_file = "CHANGELOG.txt"
changelog_format = "my-format"
```

`changelog_format` is optional when the changelog file extension matches `extension` or one of `alternative_extensions`. Commitizen guesses the format from `changelog_file` in that case.

### Format Implementation Guidelines

When creating a custom format, keep these guidelines in mind:

- **`extension`** is the standard file extension, without a dot (for example, `"txt"`). It defines `default_changelog_file` (`CHANGELOG.txt`) and the default template name (`CHANGELOG.txt.j2`).
- **`alternative_extensions`** is a set of other extensions that also map to this format when guessing from a file name.
- **`parse_version_from_title(line)`** must return a `VersionTag` when the line is a release title, otherwise `None`. Use `self.tag_rules.search_version()` so `tag_format`, `legacy_tag_formats`, and the configured `version_scheme` are respected.
- **`parse_title_level(line)`** must return a comparable title level (for example, the number of heading markers), or `None` when the line is not a title. Commitizen uses it to find the end of the unreleased section.
- The format has access to `self.config`, which is a `BaseConfig` instance containing all Commitizen settings, and to `self.tag_rules`, a `TagRules` instance.
- Commitizen guesses the format from `changelog_file` only when `changelog_format` is not set. Extension-less file names such as `CHANGELOG` or `NEWS` need an explicit `changelog_format`.

### Example: Template-based Format

A format only handles reading. To render the changelog, provide a Jinja template named after the format. Commitizen looks for `CHANGELOG.<extension>.j2` in the working directory first, then in the template loader.

CHANGELOG.txt.j2

```
{% for entry in tree %}
== {{ entry.version }}{% if entry.date %} ({{ entry.date }}){% endif %} ==
{% for change_key, changes in entry.changes.items() %}
{{ change_key }}
{% for change in changes %}
- {{ change.message }}
{% endfor %}
{% endfor %}
{% endfor %}
```

See [Changelog Template](https://commitizen-tools.github.io/commitizen/customization/changelog_template/index.md) for the template variables and how to provide a custom template.
