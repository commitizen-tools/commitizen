# Version Scheme

Version schemes are the mechanism by which Commitizen parses, compares, formats, and bumps version numbers.

For example, reading `0.3.1a0` as a PEP 440 pre-release, or `0.3.1-a0` as a SemVer pre-release.
You can write your own version scheme and publish it to `pypi` so other can use it.

If you publish your scheme, send a PR to update [third party plugins](../third-party-plugins/about.md).

## Using the Template

You can create your own version scheme by using our template and following the steps.

```sh
uvx copier copy gh:commitizen-tools/commitizen_cz_template <project_name>
```

See [commitizen_cz_template](https://github.com/commitizen-tools/commitizen_cz_template) for details.

## Creating Custom Version Schemes

If none of the built-in schemes meet your needs, you can create a custom version scheme by extending the `BaseVersion` base class and registering it as a plugin.

A version scheme is a class, and a version is an instance of that class. The class must implement the `VersionProtocol` interface. Commitizen uses the scheme to:

- Parse existing tags and version strings
- Order and compare versions
- Calculate the next version on `bump`
- Format the version as a tag

### Step 1: Create Your Scheme Class

Create a Python file (e.g., `my_scheme.py`) that extends `BaseVersion`:

```python title="my_scheme.py"
from commitizen.version_schemes import BaseVersion


class MyVersion(BaseVersion):
    """
    Custom version scheme that renders pre-releases with a dot.

    Example: 1.0.0-alpha.1
    """

    @property
    def prerelease(self) -> str | None:
        """Return the pre-release segment in the custom format."""
        if self.is_prerelease and self.pre:
            return f"{self.pre[0]}.{self.pre[1]}"
        return None

    def __str__(self) -> str:
        """Format the version with the custom pre-release separator."""
        parts = [".".join(str(x) for x in self.release)]
        if self.prerelease:
            parts.append(f"-{self.prerelease}")
        if self.local:
            parts.append(f"+{self.local}")
        return "".join(parts)
```

`BaseVersion` provides the implementation for version parsing, comparison, and `bump()`. Override only the methods that differ from PEP 440 behaviour, such as `__str__()` or `prerelease`.

### Step 2: Register as an Entry Point

Register your scheme using the `commitizen.scheme` entry point. You can do this in your `pyproject.toml`:

```toml title="pyproject.toml"
[project]
name = "my-commitizen-scheme"
version = "0.1.0"
dependencies = ["commitizen"]

[project.entry-points."commitizen.scheme"]
my-scheme = "my_scheme:MyVersion"
```

### Step 3: Install and Use

1. Install your scheme package:

   - Once your custom Commitizen scheme is packaged and published (for example, to PyPI), install it like any standard Python package:

     ```bash
     pip install my-commitizen-scheme
     ```

   - If you want to use the scheme directly from the current project source (during development), install it in editable mode ([See pip documentation](https://pip.pypa.io/en/stable/cli/pip_install/#cmdoption-e)):

     ```bash
     pip install -e .
     ```

2. Configure Commitizen to use your scheme:

   ```toml
   [tool.commitizen]
   version_scheme = "my-scheme"
   ```

   You can also select it for one command:

   ```sh
   cz bump --version-scheme my-scheme
   ```

### Scheme Implementation Guidelines

When creating a custom scheme, keep these guidelines in mind:

- **`parser`** is a regular expression used by tag formats. It must capture the version string in a named group called `version`. A version is only valid if the full tag matches this pattern.
- **`__init__(version: str)`** must raise `packaging.version.InvalidVersion` when the input does not conform to the scheme.
- **`__str__()`** must return a string that can be parsed again without loss.
- **`release`** must return the release components as a tuple of integers. Commitizen uses it for tag formatting (`major`, `minor`, `patch`) and for finding matching tags.
- **`bump()`** must return a new instance of the scheme for the next version. It receives the increment (`MAJOR`, `MINOR`, `PATCH`, or `None`), the prerelease type, the prerelease offset, the devrelease, and the build metadata.
- **Comparison operators** (`<`, `<=`, `==`, `>=`, `>`, `!=`) must be consistent with the scheme's ordering rules.
- The scheme must be a class that implements `bump()`. Commitizen warns when a registered entry point does not implement the `VersionProtocol`.

### Example: Appending a Build Segment

Commitizen reads a build metadata segment from the configured version and preserves it during a bump. You can also derive a custom display from `release`:

```python title="my_scheme.py"
from commitizen.version_schemes import BaseVersion


class MyVersion(BaseVersion):
    """
    Version scheme that renders a build number as a fourth segment.

    Example: 1.2.3.4
    """

    @property
    def build(self) -> int:
        """Return the fourth release component, or 0 when absent."""
        return self.release[3] if len(self.release) > 3 else 0

    def __str__(self) -> str:
        """Format the version as major.minor.patch.build."""
        return f"{'.'.join(str(x) for x in self.release[:3])}.{self.build}"
```

This example leverages `BaseVersion`, which handles parsing, comparison, and bumping automatically. See `SemVer` and `SemVer2` in `commitizen/version_schemes.py` for other implementations.
