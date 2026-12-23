# Contributing to Commitizen

First, thank you for taking the time to contribute! 🎉 Your contributions help make Commitizen better for everyone.

When contributing to Commitizen, we encourage you to:

1. First, check out the [issues](https://github.com/commitizen-tools/commitizen/issues) and [Features we won't add](https://commitizen-tools.github.io/commitizen/features_wont_add/index.md) to see if there's already a discussion about the change you wish to make.
1. If there's no discussion, [create an issue](https://github.com/commitizen-tools/commitizen/issues/new) to discuss your proposed changes.
1. Follow our [development workflow](#development-workflow) and guidelines below.

If you're a first-time contributor, please check out issues labeled [good first issue](https://github.com/commitizen-tools/commitizen/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) - these are specifically chosen to be beginner-friendly.

## Prerequisites & Setup

### Required Tools

1. **Python Environment**
1. Python `>=3.11`
1. [uv](https://docs.astral.sh/uv/getting-started/installation/) `>=0.9.0`
1. **Version Control & Security**
1. Git
1. Commitizen
1. [GPG](https://gnupg.org) for commit signing
   - [Installation page](https://gnupg.org/documentation/manuals/gnupg/Installation.html#Installation)
   - For Mac users: `brew install gnupg`
   - For Windows users: Download from [Gpg4win](https://www.gpg4win.org/)
   - For Linux users: Use your distribution's package manager (e.g., `apt install gnupg` for Ubuntu)

### Getting Started

1. Fork [Commitizen](https://github.com/commitizen-tools/commitizen)

1. Clone your fork:

   ```
   git clone https://github.com/YOUR_USERNAME/commitizen.git
   cd commitizen
   ```

1. Add the upstream repository:

   ```
   git remote add upstream https://github.com/commitizen-tools/commitizen.git
   ```

1. Set up the development environment:

   ```
   uv sync --dev --frozen
   ```

1. Set up pre-commit hooks:

   ```
   uv run poe setup-pre-commit
   ```

## Development Workflow

1. **Create a New Branch**

   ```
   git switch -c feature/your-feature-name
   # or
   git switch -c fix/your-bug-fix
   ```

1. **Make Your Changes**

1. Write your code

1. Add tests for new functionalities or fixes

1. Update documentation if needed

1. Follow the existing code style

1. **Testing**

1. Run the full test suite: `uv run poe all`

1. Ensure test coverage doesn't drop (we use [CodeCov](https://app.codecov.io/gh/commitizen-tools/commitizen))

1. For documentation changes, run `uv run poe doc` to check for warnings/errors

1. If you need to change some file regression snapshots, run: `uv run poe test:regen`

1. **Committing Changes**

1. Use Commitizen to make commits (we follow [conventional commits](https://www.conventionalcommits.org/))

1. Example: `cz commit`

1. **Documentation**

1. Update `docs/README.md` if needed

1. For CLI help screenshots: `uv run poe doc:screenshots`

1. Prefer [Google style documentation](https://github.com/google/styleguide/blob/gh-pages/pyguide.md#38-comments-and-docstrings), which works well with editors like VSCode and PyCharm

1. **DO NOT** update `CHANGELOG.md` (automatically generated)

1. **DO NOT** update version numbers (automatically handled)

1. **Pull Request**

1. Push your changes: `git push origin your-branch-name`

1. Create a pull request on GitHub

1. Ensure CI checks pass

1. Wait for review and address any feedback

## Use of GitHub Labels

- `good-first-issue` *(issue only)*
- `help-wanted`
- `issue-status`: needs-triage *(issue only)* **(default label for issues)**
- `issue-status: wont-fix`
- `issue-status: wont-implement`
- `issue-status: duplicate`
- `issue-status: invalid`
- `issue-status: wait-for-response`
- `issue-status: wait-for-implementation`
- `issue-status: pr-created`
- `pr-status: wait-for-review` **(default label for PRs)**
- `pr-status: reviewing`
- `pr-status: wait-for-modification`
- `pr-status: wait-for-response`
- `pr-status: ready-to-merge`
- `needs: test-case` *(PR only)*
- `needs: documentation` *(PR only)*
- `type: feature`
- `type: bug`
- `type: documentation`
- `type: refactor`
- `type: question` *(issue only)*
- `os: Windows`
- `os: Linux`
- `os: macOS`

## Issue Life Cycle

```
graph TD
    input[/issue created/] -->
    needs-triage
    needs-triage --triage--> close(wont-implement, wont-fix, duplicate, invalid)

    needs-triage --triage--> wait-for-implementation
    needs-triage --triage--> wait-for-response

    wait-for-response --response--> needs-triage

    wait-for-implementation --PR-created--> pr-created --PR-merged--> output[/close/]

    close --> output[/close/]
```

## Pull Request Life Cycle

```
flowchart TD
    input[/pull request created/] -->
    wait-for-review
    --start reviewing -->
    reviewing
    --finish review -->
    reviewed{approved}

    reviewed --Y-->
    wait-for-merge -->
    output[/merge/]

    reviewed --n-->
    require-more-information{require more information}

    require-more-information --y-->
    wait-for-response
    --response-->
    require-more-information

    require-more-information --n-->
    wait-for-modification
    --modification-received-->
    review
```

## Python EOL Versions

Python versions that reached end-of-life **MUST NOT** be marked as a BREAKING CHANGE, in order to avoid unnecessary version churn.

Users with an older Python version will receive an older `commitizen` version through their package manager (`pip`, `uv`, etc.).
