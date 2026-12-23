# Customize in configuration file

The basic steps are:

1. Define your custom committing or bumping rules in the configuration file.
1. Declare `name = "cz_customize"` in your configuration file, or add `-n cz_customize` when running Commitizen.

Warning

`cz_customize` is likely to be removed or renamed in the next major release. This change is still under discussion; you can continue using `cz_customize` for now and follow [#1385](https://github.com/commitizen-tools/commitizen/issues/1385) for the rationale, options, and current status.

The following shows the **same configuration** in TOML, JSON, and YAML; use the format your project uses.

Example:

pyproject.toml

```
[tool.commitizen]
name = "cz_customize"

[tool.commitizen.customize]
message_template = "{{change_type}}:{% if show_message %} {{message}}{% endif %}"
example = "feature: this feature enable customize through config file"
schema = "<type>: <body>"
schema_pattern = "(feature|bug fix):(\\s.*)"
bump_pattern = "^(break|new|fix|hotfix)"
bump_map = {"break" = "MAJOR", "new" = "MINOR", "fix" = "PATCH", "hotfix" = "PATCH"}
change_type_order = ["BREAKING CHANGE", "feat", "fix", "refactor", "perf"]
info_path = "cz_customize_info.txt"
info = """
This is customized info
"""
commit_parser = "^(?P<change_type>feature|bug fix):\\s(?P<message>.*)?"
changelog_pattern = "^(feature|bug fix)?(!)?"
change_type_map = {"feature" = "Feat", "bug fix" = "Fix"}

[[tool.commitizen.customize.questions]]
type = "list"
name = "change_type"
choices = [{value = "feature", name = "feature: A new feature."}, {value = "bug fix", name = "bug fix: A bug fix."}]
# choices = ["feature", "fix"]  # short version
message = "Select the type of change you are committing"

[[tool.commitizen.customize.questions]]
type = "input"
name = "message"
message = "Body."

[[tool.commitizen.customize.questions]]
type = "confirm"
name = "show_message"
message = "Do you want to add body message in commit?"
```

.cz.json

```
{
    "commitizen": {
        "name": "cz_customize",
        "customize": {
            "message_template": "{{change_type}}:{% if show_message %} {{message}}{% endif %}",
            "example": "feature: this feature enable customize through config file",
            "schema": "<type>: <body>",
            "schema_pattern": "(feature|bug fix):(\\s.*)",
            "bump_pattern": "^(break|new|fix|hotfix)",
            "bump_map": {
                "break": "MAJOR",
                "new": "MINOR",
                "fix": "PATCH",
                "hotfix": "PATCH"
            },
            "change_type_order": ["BREAKING CHANGE", "feat", "fix", "refactor", "perf"],
            "info_path": "cz_customize_info.txt",
            "info": "This is customized info",
            "commit_parser": "^(?P<change_type>feature|bug fix):\\s(?P<message>.*)?",
            "changelog_pattern": "^(feature|bug fix)?(!)?",
            "change_type_map": {"feature": "Feat", "bug fix": "Fix"},
            "questions": [
                {
                    "type": "list",
                    "name": "change_type",
                    "choices": [
                        {
                            "value": "feature",
                            "name": "feature: A new feature."
                        },
                        {
                            "value": "bug fix",
                            "name": "bug fix: A bug fix."
                        }
                    ],
                    "message": "Select the type of change you are committing"
                },
                {
                    "type": "input",
                    "name": "message",
                    "message": "Body."
                },
                {
                    "type": "confirm",
                    "name": "show_message",
                    "message": "Do you want to add body message in commit?"
                }
            ]
        }
    }
}
```

.cz.yaml

```
commitizen:
  name: cz_customize
  customize:
    message_template: '{{change_type}}:{% if show_message %} {{message}}{% endif %}'
    example: 'feature: this feature enable customize through config file'
    schema: '<type>: <body>'
    schema_pattern: '(feature|bug fix):(\\s.*)'
    bump_pattern: '^(break|new|fix|hotfix)'
    commit_parser: '^(?P<change_type>feature|bug fix):\\s(?P<message>.*)?'
    changelog_pattern: '^(feature|bug fix)?(!)?'
    change_type_map:
      feature: Feat
      bug fix: Fix
    bump_map:
      break: MAJOR
      new: MINOR
      fix: PATCH
      hotfix: PATCH
    change_type_order: ['BREAKING CHANGE', 'feat', 'fix', 'refactor', 'perf']
    info_path: cz_customize_info.txt
    info: This is customized info
    questions:
    - type: list
      name: change_type
      choices:
      - value: feature
        name: 'feature: A new feature.'
      - value: bug fix
        name: 'bug fix: A bug fix.'
      message: Select the type of change you are committing
    - type: input
      name: message
      message: 'Body.'
    - type: confirm
      name: show_message
      message: 'Do you want to add body message in commit?'
```

## Configuration File Options

| Parameter           | Type        | Default | Description                                                                                                                                                                                                                                                            |
| ------------------- | ----------- | ------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `questions`         | `Questions` | `None`  | Questions regarding the commit message. Detailed below. The type `Questions` is an alias to `Iterable[MutableMapping[str, Any]]` which is defined in `commitizen.defaults`. It expects a list of dictionaries.                                                         |
| `message_template`  | `str`       | `None`  | The template for generating message from the given answers. `message_template` should either follow [Jinja2](https://jinja.palletsprojects.com/en/2.10.x/) formatting specification, and all the variables in this template should be defined in `name` in `questions` |
| `example`           | `str`       | `""`    | (OPTIONAL) Provide an example to help understand the style. Used by `cz example`.                                                                                                                                                                                      |
| `schema`            | `str`       | `""`    | (OPTIONAL) Show the schema used. Used by `cz schema`.                                                                                                                                                                                                                  |
| `schema_pattern`    | `str`       | `""`    | (OPTIONAL) The regular expression used to do commit message validation. Used by `cz check`.                                                                                                                                                                            |
| `info_path`         | `str`       | `""`    | (OPTIONAL) The path to the file that contains explanation of the commit rules. Used by `cz info`. If not provided `cz info`, will load `info` instead.                                                                                                                 |
| `info`              | `str`       | `""`    | (OPTIONAL) Explanation of the commit rules. Used by `cz info`.                                                                                                                                                                                                         |
| `bump_map`          | `dict`      | `None`  | (OPTIONAL) Dictionary mapping the extracted information to a `SemVer` increment type (`MAJOR`, `MINOR`, `PATCH`). In JSON and YAML configs, `null` keeps a matched rule from bumping the version.                                                                      |
| `bump_pattern`      | `str`       | `None`  | (OPTIONAL) Regex to extract information from commit (subject and body)                                                                                                                                                                                                 |
| `change_type_order` | `str`       | `None`  | (OPTIONAL) List of strings used to order the Changelog. All other types will be sorted alphabetically. Default is `["BREAKING CHANGE", "Feat", "Fix", "Refactor", "Perf"]`                                                                                             |
| `commit_parser`     | `str`       | `None`  | (OPTIONAL) Regex to extract information used in creating changelog. [See more](https://commitizen-tools.github.io/commitizen/commands/changelog/)                                                                                                                      |
| `changelog_pattern` | `str`       | `None`  | (OPTIONAL) Regex to understand which commits to include in the changelog                                                                                                                                                                                               |
| `change_type_map`   | `dict`      | `None`  | (OPTIONAL) Dictionary mapping the type of the commit to a changelog entry                                                                                                                                                                                              |

### Detailed `questions` content

| Parameter           | Type   | Default | Description                                                                                                                                                                                                                                                                               |
| ------------------- | ------ | ------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `type`              | `str`  | `None`  | The type of question, passed to `questionary.prompt`. Commitizen uses `list`, `input`, and `confirm`; `list` and `input` are aliases for Questionary's `select` and `text`. Other Questionary prompt types are also supported. See [Supported question types](#supported-question-types). |
| `name`              | `str`  | `None`  | The key for the value answered by user. It's used in `message_template`                                                                                                                                                                                                                   |
| `message`           | `str`  | `None`  | Detail description for the question.                                                                                                                                                                                                                                                      |
| `choices`           | `list` | `None`  | (OPTIONAL) The choices when `type = list` or `type = select`. Either use a list of values or a list of dictionaries with `name` and `value` keys. Keyboard shortcuts can be defined via `key`. See examples above.                                                                        |
| `default`           | `Any`  | `None`  | (OPTIONAL) The default value for this question.                                                                                                                                                                                                                                           |
| `filter`            | `str`  | `None`  | (OPTIONAL) Validator for user's answer. **(Work in Progress)**                                                                                                                                                                                                                            |
| `multiline`         | `bool` | `False` | (OPTIONAL) Enable multiline support when `type = input`.                                                                                                                                                                                                                                  |
| `use_search_filter` | `bool` | `False` | (OPTIONAL) Enable search/filter functionality for list/select type questions. This allows users to type and filter through the choices.                                                                                                                                                   |
| `use_jk_keys`       | `bool` | `True`  | (OPTIONAL) Enable/disable j/k keys for navigation in list/select type questions. Set to false if you prefer arrow keys only.                                                                                                                                                              |

### Supported question types

Commitizen forwards each entry in `questions` to [`questionary.prompt`](https://github.com/tmbo/questionary), so any prompt type supported by Questionary can be used. Commitizen's built-in rules and examples use these names:

| Name      | Questionary equivalent | Notes                                                                                                    |
| --------- | ---------------------- | -------------------------------------------------------------------------------------------------------- |
| `list`    | `select`               | Backwards-compatible alias. Supports `choices`, `use_shortcuts`, `use_search_filter`, and `use_jk_keys`. |
| `input`   | `text`                 | Backwards-compatible alias. Supports `multiline`.                                                        |
| `confirm` | `confirm`              | Boolean yes/no prompt.                                                                                   |

Other Questionary prompt types include `checkbox`, `password`, `path`, `rawselect`, `autocomplete`, and `press_any_key_to_continue`. `rawlist` is an alias for `rawselect`, and `print` is a special type that displays a message instead of prompting. See [Questionary's prompt types](https://github.com/tmbo/questionary#different-question-types) for their options.

### Shortcut keys

For a basic overview of `use_shortcuts` and how the default menu looks, see the [`use_shortcuts` option](https://commitizen-tools.github.io/commitizen/config/option/#use_shortcuts).

#### `use_shortcuts` with `cz_customize`

When using `cz_customize`, enabling `use_shortcuts` lets you set an optional `key` for each list/select choice so that choice shows your chosen shortcut. Rules below.

Example:

pyproject.toml

```
[tool.commitizen]
name = "cz_customize"
use_shortcuts = true

[tool.commitizen.customize]
message_template = "{{prefix}}: {{message}}"
schema = "<type>: <body>"
schema_pattern = "(feat|fix|docs|test):(\\s.*)"

[[tool.commitizen.customize.questions]]
type = "list"
name = "prefix"
message = "Select the type of change you are committing"
choices = [
  { value = "feat", name = "feat: A new feature.", key = "f" },
  { value = "fix", name = "fix: A bug fix.", key = "x" },
  { value = "docs", name = "docs: Documentation only changes", key = "d" },
  { value = "test", name = "test: Adding or correcting tests", key = "t" }
]

[[tool.commitizen.customize.questions]]
type = "input"
name = "message"
message = "Commit body: "
```

**Rules for `key`**

| Rule       | Description                                          |
| ---------- | ---------------------------------------------------- |
| Allowed    | Lowercase `a`–`z` or digits `0`–`9` only             |
| Uniqueness | Each `key` must be unique among all choices          |
| Optional   | Omit `key` to use default numeric order (1, 2, 3, …) |
