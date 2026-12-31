import re
import sys
from pathlib import Path
from unittest.mock import ANY

import pytest
from pytest_mock import MockFixture, MockType

from commitizen import cli, cmd, commands
from commitizen.cz.exceptions import CzException
from commitizen.cz.utils import get_backup_file_path
from commitizen.exceptions import (
    CommitError,
    CommitMessageLengthExceededError,
    CustomError,
    DryRunExit,
    NoAnswersError,
    NoCommitBackupError,
    NotAGitProjectError,
    NotAllowed,
    NothingToCommitError,
)


@pytest.fixture
def commit_mock(mocker: MockFixture):
    return mocker.patch(
        "commitizen.git.commit", return_value=cmd.Command("success", "", b"", b"", 0)
    )


@pytest.fixture
def prompt_mock_feat(mocker: MockFixture):
    return mocker.patch(
        "questionary.prompt",
        return_value={
            "prefix": "feat",
            "subject": "user created",
            "scope": "",
            "is_breaking_change": False,
            "body": "closes #21",
            "footer": "",
        },
    )


@pytest.fixture
def staging_is_clean(mocker: MockFixture, tmp_git_project):
    mocker.patch("commitizen.git.is_staging_clean", return_value=False)
    return tmp_git_project


@pytest.fixture
def backup_file(tmp_git_project, monkeypatch):
    """Write backup message so Commit finds it when run from tmp_git_project."""
    monkeypatch.chdir(tmp_git_project)
    path = get_backup_file_path()
    path.write_text("backup commit", encoding="utf-8")


@pytest.mark.usefixtures("staging_is_clean", "commit_mock", "prompt_mock_feat")
def test_commit(config, success_mock: MockType):
    commands.Commit(config, {})()
    success_mock.assert_called_once()


@pytest.mark.usefixtures("staging_is_clean")
def test_commit_backup_on_failure(
    config, mocker: MockFixture, prompt_mock_feat: MockType
):
    mocker.patch(
        "commitizen.git.commit", return_value=cmd.Command("", "error", b"", b"", 9)
    )
    error_mock = mocker.patch("commitizen.out.error")

    commit_cmd = commands.Commit(config, {})
    temp_file = commit_cmd.backup_file_path
    with pytest.raises(CommitError):
        commit_cmd()

    prompt_mock_feat.assert_called_once()
    error_mock.assert_called_once()
    assert Path(temp_file).exists()


@pytest.mark.usefixtures("staging_is_clean", "prompt_mock_feat")
def test_commit_backup_uses_commit_encoding(config, mocker: MockFixture):
    """A failed commit writes the backup file with `commit_encoding`."""
    # Arrange
    config.settings["commit_encoding"] = "utf-16"
    mocker.patch(
        "commitizen.git.commit", return_value=cmd.Command("", "error", b"", b"", 9)
    )
    mocker.patch("commitizen.out.error")
    commit_cmd = commands.Commit(config, {})

    # Act
    with pytest.raises(CommitError):
        commit_cmd()

    # Assert
    assert (
        commit_cmd.backup_file_path.read_text(encoding="utf-16")
        == "feat: user created\n\ncloses #21"
    )


@pytest.mark.usefixtures("staging_is_clean")
def test_commit_retry_reads_backup_with_commit_encoding(config, commit_mock: MockType):
    """`cz commit --retry` reads the backup file with `commit_encoding`."""
    # Arrange
    config.settings["commit_encoding"] = "utf-16"
    commit_cmd = commands.Commit(config, {"retry": True})
    commit_cmd.backup_file_path.write_text("feat: add 안녕하세요 ✨", encoding="utf-16")

    # Act
    commit_cmd()

    # Assert
    commit_mock.assert_called_with("feat: add 안녕하세요 ✨", args=[])


@pytest.mark.usefixtures("staging_is_clean", "commit_mock")
def test_commit_retry_fails_no_backup(config):
    with pytest.raises(
        NoCommitBackupError, match=re.escape(NoCommitBackupError.message)
    ):
        commands.Commit(config, {"retry": True})()


@pytest.mark.usefixtures("staging_is_clean", "backup_file")
def test_commit_retry_works(
    config, success_mock: MockType, mocker: MockFixture, commit_mock: MockType
):
    prompt_mock = mocker.patch("questionary.prompt")

    commit_cmd = commands.Commit(config, {"retry": True})
    temp_file = commit_cmd.backup_file_path
    commit_cmd()

    commit_mock.assert_called_with("backup commit", args=[])
    prompt_mock.assert_not_called()
    success_mock.assert_called_once()
    assert not Path(temp_file).exists()


@pytest.mark.usefixtures("staging_is_clean")
def test_commit_retry_after_failure_no_backup(
    config, success_mock: MockType, commit_mock: MockType, prompt_mock_feat: MockType
):
    config.settings["retry_after_failure"] = True
    commands.Commit(config, {})()

    commit_mock.assert_called_with("feat: user created\n\ncloses #21", args=[])
    prompt_mock_feat.assert_called_once()
    success_mock.assert_called_once()


@pytest.mark.usefixtures("staging_is_clean", "backup_file")
def test_commit_retry_after_failure_works(
    config, success_mock: MockType, mocker: MockFixture, commit_mock: MockType
):
    prompt_mock = mocker.patch("questionary.prompt")

    config.settings["retry_after_failure"] = True
    commit_cmd = commands.Commit(config, {})
    temp_file = commit_cmd.backup_file_path
    commit_cmd()

    commit_mock.assert_called_with("backup commit", args=[])
    prompt_mock.assert_not_called()
    success_mock.assert_called_once()
    assert not Path(temp_file).exists()


@pytest.mark.usefixtures("staging_is_clean", "backup_file")
def test_commit_retry_after_failure_with_no_retry_works(
    config, success_mock: MockType, commit_mock: MockType, prompt_mock_feat: MockType
):
    config.settings["retry_after_failure"] = True
    commit_cmd = commands.Commit(config, {"no_retry": True})
    temp_file = commit_cmd.backup_file_path
    commit_cmd()

    commit_mock.assert_called_with("feat: user created\n\ncloses #21", args=[])
    prompt_mock_feat.assert_called_once()
    success_mock.assert_called_once()
    assert not Path(temp_file).exists()


@pytest.mark.usefixtures("staging_is_clean", "prompt_mock_feat")
def test_commit_command_with_dry_run_option(config):
    with pytest.raises(DryRunExit):
        commands.Commit(config, {"dry_run": True})()


@pytest.mark.usefixtures("staging_is_clean", "commit_mock", "prompt_mock_feat")
def test_commit_command_with_write_message_to_file_option(
    config, tmp_path, success_mock: MockType
):
    tmp_file = tmp_path / "message"
    commands.Commit(config, {"write_message_to_file": tmp_file})()
    success_mock.assert_called_once()
    assert tmp_file.exists()
    assert "feat: user created" in tmp_file.read_text()


@pytest.mark.usefixtures("staging_is_clean", "commit_mock", "prompt_mock_feat")
def test_commit_command_with_write_message_to_file_uses_commit_encoding(
    config, tmp_path
):
    """`--write-message-to-file` writes the message with `commit_encoding`."""
    # Arrange
    config.settings["commit_encoding"] = "utf-16"
    tmp_file = tmp_path / "message"

    # Act
    commands.Commit(config, {"write_message_to_file": tmp_file})()

    # Assert
    assert tmp_file.read_text(encoding="utf-16") == "feat: user created\n\ncloses #21"


@pytest.mark.usefixtures("staging_is_clean", "prompt_mock_feat")
def test_commit_command_with_invalid_write_message_to_file_option(config, tmp_path):
    with pytest.raises(NotAllowed):
        commands.Commit(config, {"write_message_to_file": tmp_path})()


@pytest.mark.usefixtures("staging_is_clean", "prompt_mock_feat")
def test_commit_command_with_signoff_option(
    config, success_mock: MockType, commit_mock: MockType
):
    commands.Commit(config, {"signoff": True})()

    commit_mock.assert_called_once_with(ANY, args=["-s"])
    success_mock.assert_called_once()


@pytest.mark.usefixtures("staging_is_clean", "prompt_mock_feat")
def test_commit_command_with_always_signoff_enabled(
    config, success_mock: MockType, commit_mock: MockType
):
    config.settings["always_signoff"] = True
    commands.Commit(config, {})()

    commit_mock.assert_called_once_with(ANY, args=["-s"])
    success_mock.assert_called_once()


@pytest.mark.usefixtures("staging_is_clean", "prompt_mock_feat")
def test_commit_command_with_gpgsign_and_always_signoff_enabled(
    config, success_mock: MockType, commit_mock: MockType
):
    config.settings["always_signoff"] = True
    commands.Commit(config, {"extra_cli_args": ["-S"]})()

    commit_mock.assert_called_once_with(ANY, args=["-S", "-s"])
    success_mock.assert_called_once()


@pytest.mark.usefixtures("tmp_git_project")
def test_commit_when_nothing_to_commit(config, mocker: MockFixture):
    mocker.patch("commitizen.git.is_staging_clean", return_value=True)

    with pytest.raises(NothingToCommitError, match="No files added to staging!"):
        commands.Commit(config, {})()


@pytest.mark.usefixtures("staging_is_clean", "prompt_mock_feat")
def test_commit_with_allow_empty(config, success_mock: MockType, commit_mock: MockType):
    commands.Commit(config, {"extra_cli_args": ["--allow-empty"]})()
    commit_mock.assert_called_with(
        "feat: user created\n\ncloses #21", args=["--allow-empty"]
    )
    success_mock.assert_called_once()


@pytest.mark.usefixtures("staging_is_clean", "prompt_mock_feat")
def test_commit_with_signoff_and_allow_empty(
    config, success_mock: MockType, commit_mock: MockType
):
    config.settings["always_signoff"] = True
    commands.Commit(config, {"extra_cli_args": ["--allow-empty"]})()

    commit_mock.assert_called_with(
        "feat: user created\n\ncloses #21", args=["--allow-empty", "-s"]
    )
    success_mock.assert_called_once()


@pytest.mark.usefixtures("staging_is_clean")
def test_commit_when_customized_expected_raised(config, mocker: MockFixture):
    _err = ValueError()
    _err.__context__ = CzException("This is the root custom err")
    mocker.patch("questionary.prompt", side_effect=_err)
    with pytest.raises(CustomError, match="This is the root custom err"):
        commands.Commit(config, {})()


@pytest.mark.usefixtures("staging_is_clean")
def test_commit_when_non_customized_expected_raised(config, mocker: MockFixture):
    mocker.patch("questionary.prompt", side_effect=ValueError("error message"))
    with pytest.raises(ValueError, match="error message"):
        commands.Commit(config, {})()


@pytest.mark.usefixtures("staging_is_clean")
def test_commit_when_no_user_answer(config, mocker: MockFixture):
    mocker.patch("questionary.prompt", return_value=None)
    with pytest.raises(NoAnswersError):
        commands.Commit(config, {})()


def test_commit_in_non_git_project(tmp_path, monkeypatch, config):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(NotAGitProjectError):
        commands.Commit(config, {})


@pytest.mark.usefixtures("staging_is_clean", "commit_mock", "prompt_mock_feat")
def test_commit_command_with_all_option(
    config, success_mock: MockType, mocker: MockFixture
):
    add_mock = mocker.patch("commitizen.git.add")
    commands.Commit(config, {"all": True})()
    add_mock.assert_called()
    success_mock.assert_called_once()


@pytest.mark.usefixtures("staging_is_clean", "prompt_mock_feat")
def test_commit_command_with_extra_args(
    config, success_mock: MockType, commit_mock: MockType
):
    commands.Commit(config, {"extra_cli_args": ["--", "-extra-args1", "-extra-arg2"]})()
    commit_mock.assert_called_once_with(ANY, args=["--", "-extra-args1", "-extra-arg2"])
    success_mock.assert_called_once()


@pytest.mark.usefixtures(
    "tmp_commitizen_project", "staging_is_clean", "prompt_mock_feat"
)
def test_commit_cli_extra_args_parsing(mocker: MockFixture, commit_mock: MockType):
    """Test that extra args after -- are passed as a list through the CLI."""
    mocker.patch.object(sys, "argv", ["cz", "commit", "--", "--no-verify"])
    cli.main()
    commit_mock.assert_called_once_with(ANY, args=["--no-verify"])


@pytest.mark.usefixtures("staging_is_clean")
@pytest.mark.parametrize("editor", ["vim", None])
def test_manual_edit(editor, config, mocker: MockFixture, tmp_path):
    mocker.patch("commitizen.git.get_core_editor", return_value=editor)
    subprocess_mock = mocker.patch("subprocess.call", return_value=0)

    mocker.patch("shutil.which", return_value=editor)

    test_message = "Initial commit message"
    temp_file = tmp_path / "temp_commit_message"
    temp_file.write_text(test_message)

    mock_temp_file = mocker.patch("tempfile.NamedTemporaryFile")
    mock_temp_file.return_value.__enter__.return_value.name = str(temp_file)

    commit_cmd = commands.Commit(config, {"edit": True})

    if editor is None:
        with pytest.raises(RuntimeError):
            commit_cmd.manual_edit(test_message)
    else:
        edited_message = commit_cmd.manual_edit(test_message)
        subprocess_mock.assert_called_once_with(["vim", str(temp_file)])
        assert edited_message == test_message.strip()


@pytest.fixture
def editor_script(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Use a git editor with a quoted path and an argument."""
    script = tmp_path / "my editor.py"
    script.write_text(
        "import sys\n"
        "assert sys.argv[1] == '--wait'\n"
        "with open(sys.argv[2], 'a') as f:\n"
        "    f.write(' (edited)')\n"
    )
    editor = f'"{Path(sys.executable).as_posix()}" "{script.as_posix()}"'
    monkeypatch.setenv("GIT_EDITOR", f"{editor} --wait")


@pytest.mark.usefixtures("staging_is_clean", "editor_script")
def test_manual_edit_with_editor_arguments(config):
    commit_cmd = commands.Commit(config, {"edit": True})

    assert commit_cmd.manual_edit("feat: message") == "feat: message (edited)"


@pytest.mark.usefixtures("staging_is_clean")
@pytest.mark.parametrize("editor", ["git", "git --unknown-option"])
def test_manual_edit_when_editor_fails(
    editor: str, config, monkeypatch: pytest.MonkeyPatch
):
    """`git <file>` fails: the file is not a git command."""
    monkeypatch.setenv("GIT_EDITOR", editor)
    commit_cmd = commands.Commit(config, {"edit": True})

    with pytest.raises(
        RuntimeError, match="There was a problem with the editor"
    ) as error:
        commit_cmd.manual_edit("feat: message")

    kept_file = Path(str(error.value).split("'")[-2])
    assert kept_file.read_text() == "feat: message"
    kept_file.unlink()


@pytest.mark.usefixtures("staging_is_clean")
@pytest.mark.parametrize(
    ("encoding", "commit_encoding", "file_encoding"),
    [
        ("utf-8", None, "utf-8"),
        ("utf-16", None, "utf-16"),
        ("utf-8", "utf-16", "utf-16"),
    ],
)
def test_manual_edit_keeps_non_ascii_message(
    encoding: str,
    commit_encoding: str | None,
    file_encoding: str,
    config,
    mocker: MockFixture,
):
    """The editor file uses `commit_encoding`, or `encoding` if it is not set.

    The locale encoding is not used. On Windows, it is a legacy code page
    (e.g. cp1252), which cannot encode this message.
    """
    # Arrange
    config.settings["encoding"] = encoding
    config.settings["commit_encoding"] = commit_encoding
    message = "feat: add 안녕하세요 greeting ✨"
    edited_message = "feat: add 안녕하세요 greeting ✨ (edited)"
    mocker.patch("commitizen.git.get_core_editor", return_value="vim")
    mocker.patch("shutil.which", return_value="vim")

    def edit_in_editor(argv: list[str]) -> int:
        message_file = Path(argv[1])
        assert message_file.read_text(encoding=file_encoding) == message
        message_file.write_text(edited_message, encoding=file_encoding)
        return 0

    mocker.patch("subprocess.call", side_effect=edit_in_editor)
    commit_cmd = commands.Commit(config, {"edit": True})

    # Act
    result = commit_cmd.manual_edit(message)

    # Assert
    assert result == edited_message


@pytest.mark.usefixtures("staging_is_clean", "prompt_mock_feat")
@pytest.mark.parametrize(
    "out", ["no changes added to commit", "nothing added to commit"]
)
def test_commit_when_nothing_added_to_commit(config, mocker: MockFixture, out):
    commit_mock = mocker.patch(
        "commitizen.git.commit",
        return_value=cmd.Command(
            out=out,
            err="",
            stdout=out.encode(),
            stderr=b"",
            return_code=0,
        ),
    )
    error_mock = mocker.patch("commitizen.out.error")

    commands.Commit(config, {})()

    commit_mock.assert_called_once()
    error_mock.assert_called_once_with(out)


@pytest.mark.usefixtures("staging_is_clean", "commit_mock")
def test_commit_command_with_config_message_length_limit(
    config, success_mock: MockType, prompt_mock_feat: MockType
):
    prefix = prompt_mock_feat.return_value["prefix"]
    subject = prompt_mock_feat.return_value["subject"]
    message_length = len(f"{prefix}: {subject}")

    commands.Commit(config, {"message_length_limit": message_length})()
    success_mock.assert_called_once()

    with pytest.raises(CommitMessageLengthExceededError):
        commands.Commit(config, {"message_length_limit": message_length - 1})()

    config.settings["message_length_limit"] = message_length
    success_mock.reset_mock()
    commands.Commit(config, {})()
    success_mock.assert_called_once()

    config.settings["message_length_limit"] = message_length - 1
    with pytest.raises(CommitMessageLengthExceededError):
        commands.Commit(config, {})()

    # Test config message length limit is overridden by CLI argument
    success_mock.reset_mock()
    commands.Commit(config, {"message_length_limit": message_length})()
    success_mock.assert_called_once()

    success_mock.reset_mock()
    commands.Commit(config, {"message_length_limit": 0})()
    success_mock.assert_called_once()


@pytest.mark.usefixtures("staging_is_clean")
@pytest.mark.parametrize(
    ("body", "body_length_limit"),
    [
        pytest.param(
            "This is a very long line that exceeds 72 characters and should be automatically wrapped by the system to fit within the limit",
            72,
            id="wrapping",
        ),
        pytest.param(
            "Line1 is shorter than the limit but has newline\nLine2 is shorter than the limit but has newline\nLine3 is shorter than the limit but has newline",
            100,
            id="preserves_line_breaks",
        ),
        pytest.param(
            "Line1 is shorter than the limit but has paragraph break\n\nLine2 stays in a separate paragraph",
            100,
            id="preserves_blank_lines",
        ),
        pytest.param(
            "This is a very long line that exceeds 72 characters and should NOT be wrapped when body_length_limit is set to 0",
            0,
            id="disabled",
        ),
        pytest.param(
            "",
            72,
            id="no_body",
        ),
    ],
)
def test_commit_command_body_length_limit(
    body,
    body_length_limit,
    config,
    success_mock: MockType,
    commit_mock,
    mocker: MockFixture,
    file_regression,
):
    """Parameterized test for body_length_limit feature with file regression."""
    mocker.patch(
        "questionary.prompt",
        return_value={
            "prefix": "feat",
            "subject": "add feature",
            "scope": "",
            "is_breaking_change": False,
            "body": body,
            "footer": "",
        },
    )

    commands.Commit(config, {"body_length_limit": body_length_limit})()
    success_mock.assert_called_once()
    committed_message = commit_mock.call_args[0][0]
    file_regression.check(committed_message, extension=".txt")

    lines = committed_message.split("\n")
    body_lines = lines[2:]  # Skip subject and blank line

    if body_length_limit > 0:
        for line in body_lines:
            assert len(line) <= body_length_limit, (
                f"Line exceeds {body_length_limit} chars: '{line}' ({len(line)} chars)"
            )
    elif body_length_limit == 0:
        assert len(body_lines) == 1, (
            "Body should not be wrapped when body_length_limit is set to 0"
        )


@pytest.mark.usefixtures("staging_is_clean")
def test_commit_command_uses_configured_body_length_limit_when_cli_option_is_omitted(
    config,
    commit_mock,
    mocker: MockFixture,
):
    config.settings["body_length_limit"] = 20
    mocker.patch(
        "questionary.prompt",
        return_value={
            "prefix": "feat",
            "subject": "add feature",
            "scope": "",
            "is_breaking_change": False,
            "body": "This body line should wrap at the configured limit",
            "footer": "",
        },
    )

    commands.Commit(config, {"body_length_limit": None})()

    committed_message = commit_mock.call_args[0][0]
    assert committed_message.split("\n")[2:] == [
        "This body line",
        "should wrap at the",
        "configured limit",
    ]


@pytest.mark.usefixtures("staging_is_clean")
def test_commit_command_body_length_limit_preserves_whitespace_only_lines(
    config,
    success_mock: MockType,
    commit_mock,
    mocker: MockFixture,
):
    """A whitespace-only body line must be kept, not just an empty one.

    ``textwrap.wrap`` returns ``[]`` for a whitespace-only string just like it
    does for an empty one, so ``_wrap_body`` must special-case it the same
    way to avoid silently dropping the paragraph separator. This is asserted
    directly (not via ``file_regression``) because the repository's
    trailing-whitespace pre-commit hook would strip the whitespace-only line
    from any committed fixture file, invalidating the comparison.
    """
    body = (
        "Line1 is shorter than the limit but has paragraph break"
        "\n   \n"
        "Line2 stays in a separate paragraph"
    )

    mocker.patch(
        "questionary.prompt",
        return_value={
            "prefix": "feat",
            "subject": "add feature",
            "scope": "",
            "is_breaking_change": False,
            "body": body,
            "footer": "",
        },
    )

    commands.Commit(config, {"body_length_limit": 100})()
    success_mock.assert_called_once()
    committed_message = commit_mock.call_args[0][0]
    body_lines = committed_message.split("\n")[2:]

    assert body_lines == [
        "Line1 is shorter than the limit but has paragraph break",
        "   ",
        "Line2 stays in a separate paragraph",
    ], "Whitespace-only body line should be preserved, not dropped"
