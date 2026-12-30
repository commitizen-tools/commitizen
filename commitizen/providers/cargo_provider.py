from __future__ import annotations

import fnmatch
import glob
from pathlib import Path
from typing import TYPE_CHECKING

from tomlkit import TOMLDocument, dumps, parse
from tomlkit.exceptions import NonExistentKey

from commitizen.providers.base_provider import TomlProvider

if TYPE_CHECKING:
    from tomlkit.items import AoT


class CargoProvider(TomlProvider):
    """
    Cargo version management

    With support for `workspaces`
    """

    filename = "Cargo.toml"
    lock_filename = "Cargo.lock"

    @property
    def lock_file(self) -> Path:
        return Path() / self.lock_filename

    def get(self, document: TOMLDocument) -> str:
        out = _try_get_workspace(document)["package"]["version"]
        if TYPE_CHECKING:
            assert isinstance(out, str)
        return out

    def set(self, document: TOMLDocument, version: str) -> None:
        _try_get_workspace(document)["package"]["version"] = version

    def set_version(self, version: str) -> None:
        super().set_version(version)
        if self.lock_file.is_file():
            self.set_lock_version(version)

    def set_lock_version(self, version: str) -> None:
        cargo_toml_content = parse(self.file.read_text(encoding=self._get_encoding()))
        cargo_lock_content = parse(
            self.lock_file.read_text(encoding=self._get_encoding())
        )
        packages = cargo_lock_content["package"]

        if TYPE_CHECKING:
            assert isinstance(packages, AoT)

        try:
            root_package = cargo_toml_content["package"]
            if TYPE_CHECKING:
                assert isinstance(root_package, dict)
            cargo_package_name = root_package["name"]
            # With a workspace, only `workspace.package.version` is bumped
            if "workspace" not in cargo_toml_content or isinstance(
                root_package.get("version"), dict
            ):
                for i, package in enumerate(packages):
                    if package["name"] == cargo_package_name:
                        cargo_lock_content["package"][i]["version"] = version  # type: ignore[index]
                        break
        except NonExistentKey:
            pass  # virtual manifest, there is no root package

        # A root package can have a workspace too, so always look for the members
        workspace = cargo_toml_content.get("workspace", {})
        if TYPE_CHECKING:
            assert isinstance(workspace, dict)
        workspace_members = workspace.get("members", [])
        excluded_workspace_members = workspace.get("exclude", [])
        members_inheriting: list[str] = []

        for member in workspace_members:
            for path in glob.glob(member, recursive=True):
                if any(
                    fnmatch.fnmatch(path, pattern)
                    for pattern in excluded_workspace_members
                ):
                    continue

                # Cargo ignores plain files that a glob matches
                if Path(path).is_file():
                    continue

                cargo_file = Path(path) / "Cargo.toml"
                package_content = parse(
                    cargo_file.read_text(encoding=self._get_encoding())
                ).get("package", {})
                if TYPE_CHECKING:
                    assert isinstance(package_content, dict)
                version_field = package_content.get("version")
                if (
                    isinstance(version_field, dict)
                    and version_field.get("workspace") is True
                ):
                    package_name = package_content["name"]
                    if TYPE_CHECKING:
                        assert isinstance(package_name, str)
                    members_inheriting.append(package_name)

        for i, package in enumerate(packages):
            if package["name"] in members_inheriting:
                cargo_lock_content["package"][i]["version"] = version  # type: ignore[index]

        self._write_text(self.lock_file, dumps(cargo_lock_content))


def _try_get_workspace(document: TOMLDocument) -> dict:
    try:
        workspace = document["workspace"]
        if TYPE_CHECKING:
            assert isinstance(workspace, dict)
        return workspace
    except NonExistentKey:
        return document
