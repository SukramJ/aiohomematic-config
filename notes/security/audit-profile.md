# Security audit profile

What a security audit of this package starts from. It is the input of the
owner's `security-audit` method, which several repositories share and which is
kept outside this one. The page describes structure, assumptions and decisions.
It never names an open finding. `SECURITY.md` says how to report a problem.

aiohomematic-config turns descriptions and values of Homematic devices into
data for a configuration page. It has no users, no network access and writes no
files. It runs inside Home Assistant, as part of homematicip_local.

## Attackers

| Attacker                         | Has                                                       | In scope                          |
| -------------------------------- | --------------------------------------------------------- | --------------------------------- |
| Author of an import file         | the JSON text a user imports                              | yes                               |
| Compromised or imitated CCU      | descriptions, names, channel types and values             | yes                               |
| Reader of the change history     | what the program shows from the change log                | yes                               |
| User of the program              | calls through the WebSocket commands of homematicip_local | the program decides who may do it |
| Someone who changes a build tool | the release on PyPI                                       | yes                               |

## Entry points

| Entry point                      | Protection                                      | Code                           |
| -------------------------------- | ----------------------------------------------- | ------------------------------ |
| Import of a configuration        | version, model, no `NaN`, limited nesting       | `exporter.py`                  |
| Channel type in a file name      | no path                                         | `profile_store.py`             |
| Values in the change log         | texts are hidden, number of entries is limited  | `change_log.py`                |
| Descriptions and values of a CCU | pydantic models                                 | `form_schema.py`, `session.py` |
| Schedules                        | passed on to aiohomematic, which validates them | `schedule_facade.py`           |
| Release                          | tag on `main`, equals `VERSION`, pinned tools   | `.github/workflows/`           |

## Expected from others

| Module            | Expectation                                                                        |
| ----------------- | ---------------------------------------------------------------------------------- |
| aiohomematic      | validates every value again before it is sent, refuses numbers that are not finite |
| openccu-data      | texts and tables only                                                              |
| homematicip_local | checks the rights of the user, limits the size of a message                        |
| The frontend      | renders labels, names and descriptions as text, never as HTML                      |

## Checks that already run

CodeQL for Python and the workflows, zizmor, bandit, ruff, pylint and mypy
through prek, and the tests.

## Slices

| #   | Slice    | Files                                             | Last audit           |
| --- | -------- | ------------------------------------------------- | -------------------- |
| 1   | Package  | `aiohomematic_config/`                            | 2026-12-31, 0366a398 |
| 2   | Delivery | `.github/`, `requirements*.txt`, `pyproject.toml` | 2026-12-31, 0366a398 |
