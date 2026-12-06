from __future__ import annotations

from abc import ABCMeta
from pathlib import Path
from typing import IO, TYPE_CHECKING, Any, ClassVar

from commitizen.changelog import IncrementalMergeInfo, Metadata
from commitizen.config.base_config import BaseConfig
from commitizen.git import GitTag
from commitizen.tags import TagRules, VersionTag
from commitizen.version_schemes import InvalidVersion, get_version_scheme

from . import ChangelogFormat

if TYPE_CHECKING:
    from commitizen.config.base_config import BaseConfig


class BaseFormat(ChangelogFormat, metaclass=ABCMeta):
    """
    Base class to extend to implement a changelog file format.

    Attributes:
        bare_version_rules: Rules to read release titles without the `tag_format`
            prefix and suffix. `None` if `changelog_use_bare_version` is disabled.
    """

    extension: ClassVar[str] = ""
    alternative_extensions: ClassVar[set[str]] = set()

    def __init__(self, config: BaseConfig) -> None:
        # Constructor needs to be redefined because `Protocol` prevent instantiation by default
        # See: https://bugs.python.org/issue44807
        self.config = config
        scheme = get_version_scheme(self.config.settings)
        self.tag_rules = TagRules(
            scheme=scheme,
            tag_format=self.config.settings["tag_format"],
            legacy_tag_formats=self.config.settings["legacy_tag_formats"],
            ignored_tag_formats=self.config.settings["ignored_tag_formats"],
        )
        self.bare_version_rules: TagRules | None = (
            TagRules(scheme=scheme, tag_format="$version")
            if self.config.settings["changelog_use_bare_version"]
            else None
        )

    def get_metadata(self, filepath: str) -> Metadata:
        file = Path(filepath)
        if not file.is_file():
            return Metadata()

        with file.open(encoding=self.config.settings["encoding"]) as changelog_file:
            return self.get_metadata_from_file(changelog_file)

    def get_metadata_from_file(self, file: IO[Any]) -> Metadata:
        meta = Metadata()
        unreleased_level: int | None = None
        for index, line in enumerate(file):
            # Keep the case: a tag format such as `V$version` must match the title as written.
            line = line.strip()

            unreleased: int | None = None
            if "unreleased" in line.lower():
                unreleased = self.parse_title_level(line)
            # Try to find beginning and end lines of the unreleased block
            if unreleased:
                meta.unreleased_start = index
                unreleased_level = unreleased
                continue
            elif unreleased_level and self.parse_title_level(line) == unreleased_level:
                meta.unreleased_end = index

            # Try to find the latest release done
            parsed_version = self.parse_version_from_title(line)
            if parsed_version:
                meta.latest_version = parsed_version.version
                meta.latest_version_tag = parsed_version.tag
                meta.latest_version_position = index
                break  # there's no need for more info
        if meta.unreleased_start is not None and meta.unreleased_end is None:
            meta.unreleased_end = index

        return meta

    def get_latest_full_release(self, filepath: str) -> IncrementalMergeInfo:
        file = Path(filepath)
        if not file.is_file():
            return IncrementalMergeInfo()

        with file.open(encoding=self.config.settings["encoding"]) as changelog_file:
            return self.get_latest_full_release_from_file(changelog_file)

    def get_latest_full_release_from_file(self, file: IO[Any]) -> IncrementalMergeInfo:
        latest_version_index: int | None = None
        for index, line in enumerate(file):
            latest_version_index = index
            line = line.strip()

            parsed_version = self.parse_version_from_title(line)
            if (
                parsed_version
                and not self.tag_rules.extract_version(
                    GitTag(parsed_version.tag, "", "")
                ).is_prerelease
            ):
                return IncrementalMergeInfo(name=parsed_version.tag, index=index)
        return IncrementalMergeInfo(index=latest_version_index)

    def search_version(self, text: str, last: bool = False) -> VersionTag | None:
        """
        Search the version and its tag in a release title.

        If `changelog_use_bare_version` is enabled, the title can contain
        the version without the `tag_format` prefix and suffix (e.g. `1.0.0`).
        In this case, the returned tag is built from the version with `tag_format`,
        to find the git tag of the release.
        If the title contains both a tag name and a bare version
        (e.g. a compare link), the first one (the last one if `last` is `True`) is used.
        A bare version that is not valid for the version scheme is ignored.
        """
        version_tag = self.tag_rules.search_version(text, last)
        if not self.bare_version_rules:
            return version_tag
        bare_version_tag = self.bare_version_rules.search_version(text, last)
        if not bare_version_tag:
            return version_tag
        if version_tag:
            # The bare version regex also matches inside a tag name,
            # so the tag name is kept on ties.
            if last:
                tag_end = text.rfind(version_tag.tag) + len(version_tag.tag)
                bare_end = text.rfind(bare_version_tag.tag) + len(bare_version_tag.tag)
                if tag_end >= bare_end:
                    return version_tag
            elif text.find(version_tag.tag) <= text.find(bare_version_tag.tag):
                return version_tag
        try:
            tag = self.tag_rules.normalize_tag(bare_version_tag.version)
        except InvalidVersion:
            # Not a valid version for the version scheme (e.g. `1.0.0-custom`)
            return version_tag
        return VersionTag(bare_version_tag.version, tag)

    def parse_version_from_title(self, line: str) -> VersionTag | None:
        """
        Extract the version from a title line if any
        """
        raise NotImplementedError(
            "Default `get_metadata_from_file` requires `parse_version_from_changelog` to be implemented"
        )

    def parse_title_level(self, line: str) -> int | None:
        """
        Get the title level/type of a line if any
        """
        raise NotImplementedError(
            "Default `get_metadata_from_file` requires `parse_title_type_of_line` to be implemented"
        )
