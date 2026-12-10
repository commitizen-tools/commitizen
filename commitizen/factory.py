from pathlib import Path

from commitizen import BaseCommitizen
from commitizen.config import BaseConfig
from commitizen.cz import load_plugin_from_path, registry
from commitizen.exceptions import NoCommitizenFoundException


def committer_factory(config: BaseConfig) -> BaseCommitizen:
    """Return the correct commitizen existing in the registry."""
    name: str = config.settings["name"]
    plugins = registry
    if plugin_path := config.settings.get("plugin_path"):
        # A relative path is relative to the directory of the config file.
        base_dir = config.path.parent if config.path else Path()
        plugins = {**registry, **load_plugin_from_path(base_dir / plugin_path)}
    try:
        return plugins[name](config)
    except KeyError:
        msg_error = (
            "The committer has not been found in the system.\n\n"
            f"Try running 'pip install {name}'\n"
        )
        raise NoCommitizenFoundException(msg_error)
