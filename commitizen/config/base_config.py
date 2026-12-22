from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from commitizen.defaults import DEFAULT_SETTINGS, Settings
from commitizen.exceptions import ConfigFileNotFound

if TYPE_CHECKING:
    # Self is Python 3.11+ but backported in typing-extensions
    from typing import Self


class BaseConfig:
    def __init__(self) -> None:
        self._settings: Settings = DEFAULT_SETTINGS.copy()
        self._path: Path | None = None

    def contains_commitizen_section(self) -> bool:
        """Check if the config file contains a commitizen section.

        The implementation is different for each config file type.
        """
        raise NotImplementedError()

    @property
    def settings(self) -> Settings:
        return self._settings

    @property
    def has_path(self) -> bool:
        """Check whether a configuration file path is available."""
        return self._path is not None

    @property
    def path(self) -> Path:
        """Return the configuration file path.

        Raises:
            ConfigFileNotFound: If no configuration file path has been set.
        """
        if self._path is None:
            raise ConfigFileNotFound("No configuration file path is set.")
        return self._path

    @path.setter
    def path(self, path: Path) -> None:
        self._path = Path(path)

    def set_key(self, key: str, value: object) -> Self:
        """Set or update a key in the config file.

        Currently, only strings are supported for the parameter key.
        """
        raise NotImplementedError()

    def update(self, data: Settings) -> None:
        self._settings.update(data)

    def _parse_setting(self, data: bytes | str) -> None:
        raise NotImplementedError()

    def init_empty_config_content(self) -> None:
        """Create a config file with the empty config content.

        The implementation is different for each config file type.
        """
        raise NotImplementedError()
