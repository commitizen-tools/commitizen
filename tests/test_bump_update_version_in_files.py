import re
from collections.abc import Callable
from pathlib import Path
from shutil import copyfile
from typing import TypeAlias

import pytest
from _pytest.fixtures import FixtureRequest

from commitizen import bump
from commitizen.exceptions import CurrentVersionNotFoundError

MULTIPLE_VERSIONS_INCREASE_STRING = 'version = "1.2.9"\n' * 30
MULTIPLE_VERSIONS_REDUCE_STRING = 'version = "1.2.10"\n' * 30


SampleFileFixture: TypeAlias = Callable[[str, str], Path]


@pytest.fixture
def sample_file(tmp_path: Path, data_dir: Path) -> SampleFileFixture:
    def fixture(source: str, destination: str) -> Path:
        tmp_file = tmp_path / destination
        copyfile(data_dir / source, tmp_file)
        return tmp_file

    return fixture


@pytest.fixture
def commitizen_config_file(sample_file: SampleFileFixture) -> Path:
    return sample_file("sample_pyproject.toml", "pyproject.toml")


@pytest.fixture
def python_version_file(sample_file: SampleFileFixture) -> Path:
    return sample_file("sample_version.py", "__version__.py")


@pytest.fixture
def inconsistent_python_version_file(sample_file: SampleFileFixture) -> Path:
    return sample_file("inconsistent_version.py", "__version__.py")


@pytest.fixture
def random_location_version_file(sample_file: SampleFileFixture) -> Path:
    return sample_file("sample_cargo.lock", "Cargo.lock")


@pytest.fixture
def version_repeated_file(sample_file: SampleFileFixture) -> Path:
    return sample_file("repeated_version_number.json", "package.json")


@pytest.fixture
def docker_compose_file(sample_file: SampleFileFixture) -> Path:
    return sample_file("sample_docker_compose.yaml", "docker-compose.yaml")


@pytest.fixture(
    params=(
        "multiple_versions_to_update_pyproject.toml",
        "multiple_versions_to_update_pyproject_wo_eol.toml",
    ),
    ids=("with_eol", "without_eol"),
)
def multiple_versions_to_update_poetry_lock(
    sample_file: SampleFileFixture, request: FixtureRequest
) -> Path:
    return sample_file(request.param, "pyproject.toml")


@pytest.fixture
def multiple_versions_increase_string(tmp_path: Path) -> str:
    tmp_file = tmp_path / "anyfile"
    tmp_file.write_text(MULTIPLE_VERSIONS_INCREASE_STRING)
    return str(tmp_file)


@pytest.fixture
def multiple_versions_reduce_string(tmp_path: Path) -> str:
    tmp_file = tmp_path / "anyfile"
    tmp_file.write_text(MULTIPLE_VERSIONS_REDUCE_STRING)
    return str(tmp_file)


@pytest.fixture
def version_files(
    commitizen_config_file: Path,
    python_version_file: Path,
    version_repeated_file: Path,
    docker_compose_file: Path,
) -> tuple[str, ...]:
    return (
        str(commitizen_config_file),
        str(python_version_file),
        str(version_repeated_file),
        str(docker_compose_file),
    )


def test_update_version_in_files(version_files, file_regression):
    old_version = "1.2.3"
    new_version = "2.0.0"
    bump.update_version_in_files(
        old_version,
        new_version,
        version_files,
        check_consistency=False,
        encoding="utf-8",
    )

    file_contents = ""
    for filepath in version_files:
        file_contents += Path(filepath).read_text(encoding="utf-8")
    file_regression.check(file_contents, extension=".txt")


def test_partial_update_of_file(version_repeated_file, file_regression):
    old_version = "1.2.3"
    new_version = "2.0.0"
    regex = "version"
    location = f"{version_repeated_file}:{regex}"

    bump.update_version_in_files(
        old_version, new_version, [location], check_consistency=False, encoding="utf-8"
    )
    file_regression.check(
        version_repeated_file.read_text(encoding="utf-8"), extension=".json"
    )


def test_random_location(random_location_version_file, file_regression):
    old_version = "1.2.3"
    new_version = "2.0.0"
    location = f"{random_location_version_file}:version.+Commitizen"

    bump.update_version_in_files(
        old_version, new_version, [location], check_consistency=False, encoding="utf-8"
    )
    file_regression.check(
        random_location_version_file.read_text(encoding="utf-8"), extension=".lock"
    )


def test_duplicates_are_change_with_no_regex(
    random_location_version_file, file_regression
):
    old_version = "1.2.3"
    new_version = "2.0.0"
    location = f"{random_location_version_file}:version"

    bump.update_version_in_files(
        old_version, new_version, [location], check_consistency=False, encoding="utf-8"
    )
    file_regression.check(
        random_location_version_file.read_text(encoding="utf-8"), extension=".lock"
    )


def test_version_bump_increase_string_length(
    multiple_versions_increase_string, file_regression
):
    old_version = "1.2.9"
    new_version = "1.2.10"
    location = f"{multiple_versions_increase_string}:version"

    bump.update_version_in_files(
        old_version, new_version, [location], check_consistency=False, encoding="utf-8"
    )
    file_regression.check(
        Path(multiple_versions_increase_string).read_text(encoding="utf-8"),
        extension=".txt",
    )


def test_version_bump_reduce_string_length(
    multiple_versions_reduce_string, file_regression
):
    old_version = "1.2.10"
    new_version = "2.0.0"
    location = f"{multiple_versions_reduce_string}:version"

    bump.update_version_in_files(
        old_version, new_version, [location], check_consistency=False, encoding="utf-8"
    )
    file_regression.check(
        Path(multiple_versions_reduce_string).read_text(encoding="utf-8"),
        extension=".txt",
    )


def test_file_version_inconsistent_error(
    commitizen_config_file, inconsistent_python_version_file, version_repeated_file
):
    version_files = [
        commitizen_config_file,
        inconsistent_python_version_file,
        version_repeated_file,
    ]
    old_version = "1.2.3"
    new_version = "2.0.0"
    with pytest.raises(
        CurrentVersionNotFoundError,
        match=re.escape(
            f"Current version {old_version} is not found in {inconsistent_python_version_file}.\n"
            "The version defined in commitizen configuration and the ones in "
            "version_files are possibly inconsistent."
        ),
    ):
        bump.update_version_in_files(
            old_version,
            new_version,
            version_files,
            check_consistency=True,
            encoding="utf-8",
        )


def test_multiple_versions_to_bump(
    multiple_versions_to_update_poetry_lock, file_regression
):
    old_version = "1.2.9"
    new_version = "1.2.10"
    location = f"{multiple_versions_to_update_poetry_lock}:version"

    bump.update_version_in_files(
        old_version, new_version, [location], check_consistency=False, encoding="utf-8"
    )
    file_regression.check(
        multiple_versions_to_update_poetry_lock.read_text(encoding="utf-8"),
        extension=".toml",
    )


def test_update_version_in_globbed_files(commitizen_config_file, file_regression):
    old_version = "1.2.3"
    new_version = "2.0.0"
    other = commitizen_config_file.parent / "other.toml"

    copyfile(commitizen_config_file, other)

    # Prepend full path as test assume absolute paths or cwd-relative
    version_files = [
        str(file_path) for file_path in commitizen_config_file.parent.glob("*.toml")
    ]

    bump.update_version_in_files(
        old_version,
        new_version,
        version_files,
        check_consistency=False,
        encoding="utf-8",
    )

    for file in commitizen_config_file, other:
        file_regression.check(file.read_text("utf-8"), extension=".toml")


def test_update_version_in_files_with_check_consistency_true(
    version_files: tuple[str, ...],
):
    """Test update_version_in_files with check_consistency=True (success case)."""
    old_version = "1.2.3"
    new_version = "2.0.0"

    # This should succeed because all files contain the current version
    updated_files: list[str] = bump.update_version_in_files(
        old_version,
        new_version,
        version_files,
        check_consistency=True,
        encoding="utf-8",
    )

    # Verify that all files were updated
    assert set(updated_files) == set(version_files)


def test_update_version_in_files_with_check_consistency_true_failure(
    commitizen_config_file, inconsistent_python_version_file
):
    """Test update_version_in_files with check_consistency=True (failure case)."""
    old_version = "1.2.3"
    new_version = "2.0.0"
    version_files = [commitizen_config_file, inconsistent_python_version_file]

    # This should fail because inconsistent_python_version_file doesn't contain the current version
    with pytest.raises(
        CurrentVersionNotFoundError,
        match=re.escape(
            f"Current version {old_version} is not found in {inconsistent_python_version_file}.\n"
            "The version defined in commitizen configuration and the ones in "
            "version_files are possibly inconsistent."
        ),
    ):
        bump.update_version_in_files(
            old_version,
            new_version,
            version_files,
            check_consistency=True,
            encoding="utf-8",
        )


@pytest.mark.parametrize(
    ("encoding", "filename"),
    [
        ("latin-1", "test_latin1.txt"),
        ("utf-16", "test_utf16.txt"),
    ],
    ids=["latin-1", "utf-16"],
)
def test_update_version_in_files_with_different_encodings(tmp_path, encoding, filename):
    """Test update_version_in_files with different encodings."""
    # Create a test file with the specified encoding
    test_file = tmp_path / filename
    content = f'version = "1.2.3"\n# This is a test file with {encoding} encoding\n'
    test_file.write_text(content, encoding=encoding)

    old_version = "1.2.3"
    new_version = "2.0.0"

    updated_files = bump.update_version_in_files(
        old_version,
        new_version,
        [str(test_file)],
        check_consistency=True,
        encoding=encoding,
    )

    # Verify the file was updated
    assert len(updated_files) == 1
    assert str(test_file) in updated_files

    # Verify the content was updated correctly
    updated_content = test_file.read_text(encoding=encoding)
    assert f'version = "{new_version}"' in updated_content
    assert f'version = "{old_version}"' not in updated_content


def test_update_version_in_files_return_value(version_files):
    """Test that update_version_in_files returns the correct list of updated files."""
    old_version = "1.2.3"
    new_version = "2.0.0"

    updated_files = bump.update_version_in_files(
        old_version,
        new_version,
        version_files,
        check_consistency=False,
        encoding="utf-8",
    )

    # Verify return value is a list
    assert isinstance(updated_files, list)

    # Verify all files in the input are in the returned list
    assert set(version_files) == set(updated_files)

    # Verify the returned paths are strings
    assert all(isinstance(file_path, str) for file_path in updated_files)


def test_update_version_in_files_return_value_partial_update(tmp_path):
    """Test return value when only some files are updated."""
    # Create two test files
    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    # File1 contains the version to update
    file1.write_text('version = "1.2.3"\n')

    # File2 doesn't contain the version
    file2.write_text("some other content\n")

    old_version = "1.2.3"
    new_version = "2.0.0"

    updated_files = bump.update_version_in_files(
        old_version,
        new_version,
        [str(file1), str(file2)],
        check_consistency=False,
        encoding="utf-8",
    )

    # Verify return value
    assert isinstance(updated_files, list)
    assert len(updated_files) == 2  # Both files should be in the list
    assert str(file1) in updated_files
    assert str(file2) in updated_files

    # Verify file1 was actually updated
    content1 = file1.read_text(encoding="utf-8")
    assert f'version = "{new_version}"' in content1

    # Verify file2 was not changed
    content2 = file2.read_text(encoding="utf-8")
    assert content2 == "some other content\n"


def test_update_version_does_not_replace_longer_versions(tmp_path):
    """Bumping 1.2.3 must not rewrite 11.2.3 or 1.2.30, which merely
    contain it as a substring."""
    # Arrange
    version_file = tmp_path / "versions.py"
    version_file.write_text(
        'version = "1.2.3"\ndep = "11.2.3"\nother = "1.2.30"\ntag = "v1.2.3"\n'
    )

    # Act
    bump.update_version_in_files(
        "1.2.3",
        "2.0.0",
        [str(version_file)],
        check_consistency=True,
        encoding="utf-8",
    )

    # Assert
    assert version_file.read_text(encoding="utf-8") == (
        'version = "2.0.0"\ndep = "11.2.3"\nother = "1.2.30"\ntag = "v2.0.0"\n'
    )


def test_longer_version_alone_is_inconsistent(tmp_path):
    """A file containing only 11.2.3 does not contain version 1.2.3, so
    the consistency check must fail instead of rewriting it."""
    # Arrange
    version_file = tmp_path / "versions.py"
    version_file.write_text('dep = "11.2.3"\n')

    # Act / Assert
    with pytest.raises(CurrentVersionNotFoundError):
        bump.update_version_in_files(
            "1.2.3",
            "2.0.0",
            [str(version_file)],
            check_consistency=True,
            encoding="utf-8",
        )
    assert version_file.read_text(encoding="utf-8") == 'dep = "11.2.3"\n'


def test_update_version_bumps_trailing_zero_components(tmp_path):
    """A four-part version padded with zero, such as
    AssemblyVersion("1.2.3.0"), is version 1.2.3 and must bump to
    2.0.0.0 and pass the consistency check. A non-zero extra
    component (1.2.3.4) is a different version and stays untouched."""
    # Arrange
    version_file = tmp_path / "AssemblyInfo.cs"
    version_file.write_text(
        '[assembly: AssemblyVersion("1.2.3.0")]\nother = "1.2.3.0.0"\ndep = "1.2.3.4"\n'
    )

    # Act
    bump.update_version_in_files(
        "1.2.3",
        "2.0.0",
        [str(version_file)],
        check_consistency=True,
        encoding="utf-8",
    )

    # Assert
    assert version_file.read_text(encoding="utf-8") == (
        '[assembly: AssemblyVersion("2.0.0.0")]\nother = "2.0.0.0.0"\ndep = "1.2.3.4"\n'
    )


def test_nonzero_extra_component_alone_is_inconsistent(tmp_path):
    """Files with only 1.2.3.4 or 1.2.3.0.1 do not contain version
    1.2.3, so the consistency check must fail instead of rewriting
    them."""
    # Arrange
    version_file = tmp_path / "versions.py"
    version_file.write_text('dep = "1.2.3.4"\nother = "1.2.3.0.1"\n')

    # Act / Assert
    with pytest.raises(CurrentVersionNotFoundError):
        bump.update_version_in_files(
            "1.2.3",
            "2.0.0",
            [str(version_file)],
            check_consistency=True,
            encoding="utf-8",
        )
    assert version_file.read_text(encoding="utf-8") == (
        'dep = "1.2.3.4"\nother = "1.2.3.0.1"\n'
    )
