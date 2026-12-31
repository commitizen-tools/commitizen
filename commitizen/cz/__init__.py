from __future__ import annotations

import importlib
import importlib.util
import inspect
import pkgutil
import warnings
from collections.abc import Iterable
from importlib import metadata
from typing import TYPE_CHECKING

from commitizen.exceptions import NoCommitizenFoundException

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from commitizen.cz.base import BaseCommitizen


def discover_plugins(
    path: Iterable[str] | None = None,
) -> dict[str, type[BaseCommitizen]]:
    """Discover commitizen plugins on the path

    Args:
        path (Path, optional): If provided, 'path' should be either None or a list of paths to look for
    modules in. If path is None, all top-level modules on sys.path.. Defaults to None.

    Returns:
        Dict[str, Type[BaseCommitizen]]: Registry with found plugins
    """
    for _, name, _ in pkgutil.iter_modules(path):
        if name.startswith("cz_"):
            mod = importlib.import_module(name)
            if hasattr(mod, "discover_this"):
                warnings.warn(
                    UserWarning(
                        f"Legacy plugin '{name}' has been ignored: please expose it the 'commitizen.plugin' entrypoint"
                    )
                )

    return {
        ep.name: ep.load() for ep in metadata.entry_points(group="commitizen.plugin")
    }


def load_plugin_from_path(path: Path) -> dict[str, type[BaseCommitizen]]:
    """Load a commitizen plugin from a local Python file.

    The `plugin_path` setting uses this function, so that a project can use
    its own rules without a package that exposes a `commitizen.plugin`
    entrypoint.

    Args:
        path: Python file that defines exactly one `BaseCommitizen` subclass.

    Returns:
        Registry with one item. The key is the file name without the suffix.

    Raises:
        NoCommitizenFoundException: The file does not exist, or it does not
            define exactly one `BaseCommitizen` subclass.

    Notes:
        Only the classes defined in the file count. Classes that the file
        imports, such as `ConventionalCommitsCz`, are ignored.
    """
    from commitizen.cz.base import BaseCommitizen

    if not path.is_file():
        raise NoCommitizenFoundException(f"The plugin file '{path}' does not exist.")

    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec is None or spec.loader is None:
        raise NoCommitizenFoundException(f"Cannot load the plugin file '{path}'.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    classes = [
        obj
        for obj in vars(module).values()
        if inspect.isclass(obj)
        and issubclass(obj, BaseCommitizen)
        and obj.__module__ == module.__name__
    ]
    if len(classes) != 1:
        raise NoCommitizenFoundException(
            f"The plugin file '{path}' must define exactly one subclass of "
            f"BaseCommitizen, found {len(classes)}."
        )
    return {path.stem: classes[0]}


registry: dict[str, type[BaseCommitizen]] = discover_plugins()
