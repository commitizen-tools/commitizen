import pytest
from pytest_mock import MockFixture

from commitizen.cz import exceptions, utils


def test_required_validator():
    assert utils.required_validator("test") == "test"

    with pytest.raises(exceptions.AnswerRequiredError):
        utils.required_validator("")


def test_multiple_line_breaker():
    message = "this is the first line    | and this is the second line   "
    result = utils.multiple_line_breaker(message)
    assert result == "this is the first line\nand this is the second line"

    result = utils.multiple_line_breaker(message, "is")
    assert result == "th\n\nthe first line    | and th\n\nthe second line"


def test_get_backup_file_path_no_project_root(mocker: MockFixture):
    project_root_mock = mocker.patch("commitizen.git.find_git_project_root")
    project_root_mock.return_value = None
    assert utils.get_backup_file_path()


@pytest.mark.parametrize("folder", ["nested-project-folder", "项目文件夹"])
def test_get_backup_file_path_long_project(tmp_path, monkeypatch, mocker, folder):
    """Keep failed commit messages writable in deeply nested projects."""
    # Arrange
    project = tmp_path.joinpath(*([folder] * 16))
    root = mocker.patch("commitizen.git.find_git_project_root", return_value=project)
    mocker.patch("tempfile.gettempdir", return_value=str(tmp_path))
    monkeypatch.setenv("USER", "test-user")

    # Act
    backup = utils.get_backup_file_path()
    backup.write_text("fix: keep my message", encoding="utf-8")

    # Assert
    assert backup.read_text(encoding="utf-8") == "fix: keep my message"
    assert utils.get_backup_file_path() == backup
    root.return_value = project / "other"
    assert utils.get_backup_file_path() != backup
    root.return_value = project
    monkeypatch.setenv("USER", "other-user")
    assert utils.get_backup_file_path() != backup


def test_get_backup_file_path_preserves_short_names(tmp_path, monkeypatch, mocker):
    """Existing retry files remain available for short project paths."""
    # Arrange
    mocker.patch("commitizen.git.find_git_project_root", return_value=tmp_path)
    monkeypatch.setenv("USER", "test-user")

    # Act
    backup = utils.get_backup_file_path()

    # Assert
    project = tmp_path.as_posix().replace("/", "%")
    assert backup.name == f"cz.commit%test-user%{project}.backup"
