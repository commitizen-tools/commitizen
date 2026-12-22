from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from commitizen import defaults
from commitizen.changelog_formats import (
    KNOWN_CHANGELOG_FORMATS,
    ChangelogFormat,
    _guess_changelog_format,
    get_changelog_format,
)
from commitizen.exceptions import ChangelogFormatUnknown

if TYPE_CHECKING:
    from commitizen.config.base_config import BaseConfig


@pytest.mark.parametrize("format", KNOWN_CHANGELOG_FORMATS.values())
def test_guess_format(format: type[ChangelogFormat]):
    assert _guess_changelog_format(f"CHANGELOG.{format.extension}") is format
    for ext in format.alternative_extensions:
        assert _guess_changelog_format(f"CHANGELOG.{ext}") is format


@pytest.mark.parametrize("filename", ["CHANGELOG", "NEWS", "file.unknown", None])
def test_guess_format_unknown(filename: str):
    assert _guess_changelog_format(filename) is None


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        pytest.param(name, format, id=name)
        for name, format in KNOWN_CHANGELOG_FORMATS.items()
    ],
)
def test_get_format(config: BaseConfig, name: str, expected: type[ChangelogFormat]):
    config.settings["changelog_format"] = name
    assert isinstance(get_changelog_format(config), expected)


@pytest.mark.parametrize("filename", [None, ""])
def test_get_format_empty_filename(config: BaseConfig, filename: str | None):
    config.settings["changelog_format"] = defaults.CHANGELOG_FORMAT
    assert isinstance(
        get_changelog_format(config, filename),
        KNOWN_CHANGELOG_FORMATS[defaults.CHANGELOG_FORMAT],
    )


@pytest.mark.parametrize("filename", [None, ""])
def test_get_format_empty_filename_no_setting(config: BaseConfig, filename: str | None):
    config.settings["changelog_format"] = None
    with pytest.raises(ChangelogFormatUnknown):
        get_changelog_format(config, filename)


@pytest.mark.parametrize("filename", ["extensionless", "file.unknown"])
def test_get_format_unknown(config: BaseConfig, filename: str | None):
    with pytest.raises(ChangelogFormatUnknown):
        get_changelog_format(config, filename)


UPPERCASE_TAG_TITLES = {
    "markdown": "## V1.0.0 (2024-01-01)\n",
    "asciidoc": "== V1.0.0 (2024-01-01)\n",
    "textile": "h2. V1.0.0 (2024-01-01)\n",
    "restructuredtext": "V1.0.0 (2024-01-01)\n-------------------\n",
}


@pytest.mark.parametrize(
    "name", [pytest.param(name, id=name) for name in UPPERCASE_TAG_TITLES]
)
def test_get_metadata_keeps_tag_case(config: BaseConfig, tmp_path, name: str):
    """A tag format with an uppercase letter (`V$version`) is found in the changelog.

    `cz changelog --incremental` relies on this to know where the last release starts;
    without it the whole history is written again.
    """
    config.settings["changelog_format"] = name
    config.settings["tag_format"] = "V$version"
    format = get_changelog_format(config)
    changelog = tmp_path / f"CHANGELOG.{format.extension}"
    changelog.write_text(f"{UPPERCASE_TAG_TITLES[name]}\n- feat\n")

    metadata = format.get_metadata(str(changelog))

    assert metadata.latest_version == "1.0.0"
    assert metadata.latest_version_tag == "V1.0.0"
    if name != "restructuredtext":  # it has no `get_latest_full_release`
        assert format.get_latest_full_release(str(changelog)).name == "V1.0.0"
