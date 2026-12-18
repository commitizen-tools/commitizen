from __future__ import annotations

import json
from typing import TYPE_CHECKING

from commitizen.exceptions import InvalidConfigurationError
from commitizen.git import smart_open

from .base_config import BaseConfig

if TYPE_CHECKING:
    import sys
    from pathlib import Path

    # Self is Python 3.11+ but backported in typing-extensions
    if sys.version_info < (3, 11):
        from typing_extensions import Self
    else:
        from typing import Self


def dump_json(document: object, *, indent: int, encoding: str) -> str:
    """Serialize `document` to JSON text that `encoding` can write.

    Non-ASCII characters are kept as they are, as `npm` and `composer` do.
    If `encoding` cannot hold a character (e.g. `✓` with `cp1252`, or a lone
    surrogate with `utf-8`), all non-ASCII characters are escaped instead.

    The text is built before the file is opened, so an encoding error cannot
    leave a truncated file on disk.
    """
    text = json.dumps(document, indent=indent, ensure_ascii=False)
    try:
        text.encode(encoding)
    except UnicodeEncodeError:
        return json.dumps(document, indent=indent)
    return text


class JsonConfig(BaseConfig):
    def __init__(self, *, data: bytes | str, path: Path) -> None:
        super().__init__()
        self.path = path
        self._parse_setting(data)

    def contains_commitizen_section(self) -> bool:
        with self.path.open("rb") as json_file:
            try:
                config_doc = json.load(json_file)
            except json.JSONDecodeError:
                return False
        return config_doc.get("commitizen") is not None

    def init_empty_config_content(self) -> None:
        with smart_open(
            self.path, "a", encoding=self._settings["encoding"]
        ) as json_file:
            json.dump({"commitizen": {}}, json_file)

    def set_key(self, key: str, value: object) -> Self:
        with self.path.open("rb") as f:
            config_doc = json.load(f)

        config_doc["commitizen"][key] = value
        encoding = self._settings["encoding"]
        text = dump_json(config_doc, indent=2, encoding=encoding)
        with smart_open(self.path, "w", encoding=encoding) as f:
            f.write(text)
        return self

    def _parse_setting(self, data: bytes | str) -> None:
        """We expect to have a section in .cz.json looking like

        ```
        {
            "commitizen": {
                "name": "cz_conventional_commits"
            }
        }
        ```
        """
        try:
            doc = json.loads(data)
        except json.JSONDecodeError as e:
            raise InvalidConfigurationError(f"Failed to parse {self.path}: {e}")

        try:
            self.settings.update(doc["commitizen"])
        except KeyError:
            pass
