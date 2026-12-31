# Version Provider

Version providers are the mechanism by which Commitizen reads and writes version information in your project.

Like for example, reading the `version` from a `pyproject.toml` or from a `Cargo.toml`.
You can write your own version provider and publish it to `pypi` so other can use it.

If you publish your provider, send a PR to update [third party plugins](../third-party-plugins/about.md).

## Using the Template

You can create your own version provider by using our template and following the steps.

```sh
uvx copier copy gh:commitizen-tools/commitizen_cz_template <project_name>
```

See [commitizen_cz_template](https://github.com/commitizen-tools/commitizen_cz_template) for details.

## Creating Custom Version Providers

If none of the built-in providers meet your needs, you can create a custom version provider by extending the `VersionProvider` base class and registering it as a plugin.

### Step 1: Create Your Provider Class

Create a Python file (e.g., `my_provider.py`) that extends `VersionProvider`:

```python title="my_provider.py"
from pathlib import Path
from commitizen.providers import VersionProvider


class MyProvider(VersionProvider):
    """
    Custom version provider that reads/writes from a VERSION file.
    """

    def get_version(self) -> str:
        """Read version from VERSION file."""
        version_file = Path("VERSION")
        if not version_file.is_file():
            return "0.0.0"
        return version_file.read_text().strip()

    def set_version(self, version: str) -> None:
        """Write version to VERSION file."""
        version_file = Path("VERSION")
        version_file.write_text(f"{version}\n")
        self.updated_files.append(str(version_file))
```

### Step 2: Register as an Entry Point

Register your provider using the `commitizen.provider` entry point. You can do this in your `pyproject.toml`:

```toml title="pyproject.toml"
[project]
name = "my-commitizen-provider"
version = "0.1.0"
dependencies = ["commitizen"]

[project.entry-points."commitizen.provider"]
my-provider = "my_provider:MyProvider"
```

### Step 3: Install and Use

1. Install your provider package:

   - Once your custom Commitizen provider is packaged and published (for example, to PyPI), install it like any standard Python package:

     ```bash
     pip install my-commitizen-provider
     ```

   - If you want to use the provider directly from the current project source (during development), install it in editable mode ([See pip documentation](https://pip.pypa.io/en/stable/cli/pip_install/#cmdoption-e)):

     ```bash
     pip install -e .
     ```

2. Configure Commitizen to use your provider:

   ```toml
   [tool.commitizen]
   version_provider = "my-provider"
   ```

### Provider Implementation Guidelines

When creating a custom provider, keep these guidelines in mind:

- **`get_version()`** should return a string representing the current version. If no version is found, you can return `"0.0.0"` or raise an appropriate exception.
- **`set_version(version: str)`** should write the version to your chosen storage location. The version string will be properly formatted according to your `version_scheme` setting.
- Add each path you write to `self.updated_files` so `cz bump` can commit it. `FileProvider._write_text` records the path for you. If the provider reports no paths, Commitizen detects tracked files that acquire unstaged changes during `set_version`.
- The provider has access to `self.config`, which is a `BaseConfig` instance containing all Commitizen settings.
- For file-based providers, consider using the `FileProvider` or `JsonProvider`/`TomlProvider` base classes from `commitizen.providers.base_provider` to simplify implementation.

### Example: JSON-based Provider

Here's a more complete example using the `JsonProvider` base class:

```python title="json_version_provider.py"
from commitizen.providers.base_provider import JsonProvider


class JsonVersionProvider(JsonProvider):
    """
    Version provider that uses a custom version.json file.
    """

    filename = "version.json"

    def get(self, document):
        """Extract version from JSON document."""
        return document["version"]

    def set(self, document, version):
        """Set version in JSON document."""
        document["version"] = version
```

This example leverages the `JsonProvider` base class, which handles file reading, writing, and JSON parsing automatically.
