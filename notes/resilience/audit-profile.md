# Resilience profile

Input for the owner's `resilience-audit` method. Describes structure and promises, never open findings.

aiohomematic-config is a library without a process, files or connections of its own. It runs inside Home Assistant as part of homematicip_local. "State" is what it gives the host to keep, "events" are what it has to survive there.

## What a user would lose

1. A device configuration that is written wrongly: a wrong diff of a session, or an import for another device.
2. An exported configuration that a later version does not read.
3. The change history.
4. Unsaved input in the configuration page.

## State

| State                           | Where it is kept                       | Written when         | Can it be recreated | Version mark                             | Code               |
| ------------------------------- | -------------------------------------- | -------------------- | ------------------- | ---------------------------------------- | ------------------ |
| Exported configuration          | a file of the user                     | on request           | no                  | `version`, `1.0` since the first release | `exporter.py`      |
| Change history                  | `Store` of homematicip_local           | after each change    | no                  | none here; the store of the host has one | `change_log.py`    |
| Editing session                 | memory of homematicip_local            | with each input      | by the user         | -                                        | `session.py`       |
| Link profiles, by receiver type | memory, from the files of openccu-data | at the first request | yes                 | none                                     | `profile_store.py` |

## Supported upgrades

| From                                         | To      | Way back   | Where it is promised                             |
| -------------------------------------------- | ------- | ---------- | ------------------------------------------------ |
| change history of any release since 2026.2.6 | current | not stated | decision of the owner, 2027-01-01                |
| exported files of any release since 2026.2.1 | current | not stated | decision of the owner, 2027-01-01; `docs/api.md` |

## Dependencies

| Needs                                               | If it is gone at start                                                     | If it goes while running        | Code                                                     |
| --------------------------------------------------- | -------------------------------------------------------------------------- | ------------------------------- | -------------------------------------------------------- |
| openccu-data: link profiles and aliases             | no profiles; a damaged file is logged and read again with the next request | same, for a type not loaded yet | `profile_store.py`                                       |
| openccu-data through aiohomematic: texts, easymodes | technical names instead of texts, no profiles                              | loaded once, stays              | `labels.py`, `form_schema.py`, `master_profile_store.py` |
| aiohomematic: schedules of a device                 | -                                                                          | the error reaches the caller    | `schedule_facade.py`                                     |

Lower limits of both packages are in `pyproject.toml`; homematicip_local pins exact versions.

## Promises

| Event                                      | What the documentation promises | Where                          |
| ------------------------------------------ | ------------------------------- | ------------------------------ |
| Import of a file with another version      | refused with a `ValueError`     | `import_configuration`         |
| Entries of the history with missing fields | read, with empty values         | `test_change_log.py`           |
| Entries of the history with a wrong shape  | left out, with a warning        | `ConfigChangeLog.load_entries` |
| A device changes while a session is open   | not stated                      | -                              |

## Growth

| What grows with time or use   | Limit                                        | Code               |
| ----------------------------- | -------------------------------------------- | ------------------ |
| Entries of the change history | 500                                          | `change_log.py`    |
| Undo steps of a session       | 1000                                         | `session.py`       |
| Loaded link profiles          | one entry per channel type that is asked for | `profile_store.py` |

## Checks that already run

| Check                                                         | Covers                                                                                                | Does not cover                             |
| ------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- | ------------------------------------------ |
| `tests/test_change_log.py`, `test_exporter.py`                | round trip, limit, missing fields, wrong version                                                      | -                                          |
| `tests/test_old_releases.py`                                  | export and history written by the code of 2026.2.1, 2026.2.2, 2026.2.6 and 2026.12.1; damaged entries | the releases between them                  |
| `tests/test_profile_store.py`, `test_master_profile_store.py` | real files of openccu-data, aliases, no path                                                          | several requests at once                   |
| `tests/test_damaged_data.py`                                  | damaged files, one unusable description or profile, sessions with absent and odd values               | values a JSON document cannot carry        |
| `tests/test_session.py`                                       | undo, redo, diff, validation                                                                          | values that change on the device meanwhile |
| Python 3.14, 3.14t and 3.15 in the workflow                   | the tests                                                                                             | the lower limits of the dependencies       |

## Accepted by decision

| Limit                                                   | Where it is recorded      |
| ------------------------------------------------------- | ------------------------- |
| The history shows that a text was changed, not the text | `changelog.md`, 2026.12.2 |

## Slices

| #   | Slice (event, process)                                                     | Files                                            | Catalogue topics | Last audit           |
| --- | -------------------------------------------------------------------------- | ------------------------------------------------ | ---------------- | -------------------- |
| 1   | Update and way back: history, exported files, versions of the dependencies | `change_log.py`, `exporter.py`, `pyproject.toml` | A, B, C          | 2027-01-01, a43c9f30 |
| 2   | Long run in Home Assistant: sessions, caches, damaged or missing data      | the other modules of `aiohomematic_config/`      | C, E, F, G, M    | 2027-01-01, a43c9f30 |
