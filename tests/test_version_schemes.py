from __future__ import annotations

from importlib import metadata
from typing import TYPE_CHECKING

import pytest

from commitizen.exceptions import VersionSchemeUnknown
from commitizen.version_schemes import (
    InvalidVersion,
    Pep440,
    SemVer,
    SemVer2,
    get_version_scheme,
)

if TYPE_CHECKING:
    from pytest_mock import MockerFixture

    from commitizen.config.base_config import BaseConfig


def test_default_version_scheme_is_pep440(config: BaseConfig):
    scheme = get_version_scheme(config.settings)
    assert scheme is Pep440


def test_version_scheme_from_config(config: BaseConfig):
    config.settings["version_scheme"] = "semver"
    scheme = get_version_scheme(config.settings)
    assert scheme is SemVer


def test_version_scheme_from_name(config: BaseConfig):
    config.settings["version_scheme"] = "pep440"
    scheme = get_version_scheme(config.settings, "semver")
    assert scheme is SemVer


def test_raise_for_unknown_version_scheme(config: BaseConfig):
    with pytest.raises(VersionSchemeUnknown):
        get_version_scheme(config.settings, "unknown")


def test_version_scheme_from_deprecated_config(config: BaseConfig):
    config.settings["version_type"] = "semver"
    with pytest.warns(DeprecationWarning, match="Please use `version_scheme` instead"):
        scheme = get_version_scheme(config.settings)
    assert scheme is SemVer


def test_version_scheme_from_config_priority(config: BaseConfig):
    config.settings["version_scheme"] = "pep440"
    config.settings["version_type"] = "semver"
    with pytest.warns(DeprecationWarning, match="Please use `version_scheme` instead"):
        scheme = get_version_scheme(config.settings)
    assert scheme is Pep440


def test_warn_if_version_protocol_not_implemented(
    config: BaseConfig, mocker: MockerFixture
):
    class NotVersionProtocol:
        pass

    ep = mocker.Mock()
    ep.load.return_value = NotVersionProtocol
    mocker.patch.object(metadata, "entry_points", return_value=(ep,))

    with pytest.warns() as warnings:
        get_version_scheme(config.settings, "any")
    assert "Version scheme any does not implement the VersionProtocol" in str(
        warnings[0].message
    )


@pytest.mark.parametrize(
    ("increment", "expected"),
    [("PATCH", "1!1.0.1"), ("MINOR", "1!1.1.0"), ("MAJOR", "1!2.0.0")],
)
def test_pep440_bump_preserves_epoch(increment, expected):
    """Bump must keep the PEP 440 epoch.

    Dropping it produces a version lower than the current one,
    e.g. 1!1.0.0 bumped by PATCH gave 1.0.1.
    """
    # Arrange
    current = Pep440("1!1.0.0")

    # Act
    new_version = current.bump(increment)

    # Assert
    assert str(new_version) == expected
    assert new_version > current


@pytest.mark.parametrize("scheme", [SemVer, SemVer2])
def test_semver_rejects_epoch(scheme):
    """SemVer has no epoch segment, so an epoch version must fail."""
    # Act / Assert
    with pytest.raises(InvalidVersion, match="epoch"):
        scheme("1!1.0.0")
