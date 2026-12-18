from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar

from commitizen.providers.base_provider import JsonProvider

if TYPE_CHECKING:
    from collections.abc import Mapping


class NpmProvider(JsonProvider):
    """
    npm package.json and package-lock.json version management
    """

    indent: ClassVar[int] = 2
    package_filename = "package.json"
    lock_filename = "package-lock.json"
    shrinkwrap_filename = "npm-shrinkwrap.json"

    @property
    def package_file(self) -> Path:
        return Path() / self.package_filename

    @property
    def lock_file(self) -> Path:
        return Path() / self.lock_filename

    @property
    def shrinkwrap_file(self) -> Path:
        return Path() / self.shrinkwrap_filename

    def get_version(self) -> str:
        """
        Get the current version from package.json
        """
        package_document = json.loads(
            self.package_file.read_text(encoding=self._get_encoding())
        )
        return self.get_package_version(package_document)

    def set_version(self, version: str) -> None:
        package_document = self.set_package_version(
            json.loads(self.package_file.read_text(encoding=self._get_encoding())),
            version,
        )
        self._write_text(
            self.package_file,
            json.dumps(package_document, indent=self.indent) + "\n",
        )
        if self.lock_file.is_file():
            lock_document = self.set_lock_version(
                json.loads(self.lock_file.read_text(encoding=self._get_encoding())),
                version,
            )
            self._write_text(
                self.lock_file,
                json.dumps(lock_document, indent=self.indent) + "\n",
            )
        if self.shrinkwrap_file.is_file():
            shrinkwrap_document = self.set_shrinkwrap_version(
                json.loads(
                    self.shrinkwrap_file.read_text(encoding=self._get_encoding())
                ),
                version,
            )
            self._write_text(
                self.shrinkwrap_file,
                json.dumps(shrinkwrap_document, indent=self.indent) + "\n",
            )

    def get_package_version(self, document: Mapping[str, str]) -> str:
        return document["version"]

    def set_package_version(
        self, document: dict[str, Any], version: str
    ) -> dict[str, Any]:
        document["version"] = version
        return document

    def set_lock_version(
        self, document: dict[str, Any], version: str
    ) -> dict[str, Any]:
        document["version"] = version
        # lockfileVersion 1 (npm 5 and 6) has no "packages"
        if "packages" in document:
            document["packages"][""]["version"] = version
        return document

    def set_shrinkwrap_version(
        self, document: dict[str, Any], version: str
    ) -> dict[str, Any]:
        document["version"] = version
        # lockfileVersion 1 (npm 5 and 6) has no "packages"
        if "packages" in document:
            document["packages"][""]["version"] = version
        return document
