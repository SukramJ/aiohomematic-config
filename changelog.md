# Version 2027.1.0 (2027-01-01)

- `import_configuration` reads files that were exported with release 2026.2.1. They name the model `device_type`
- `ConfigChangeLog.load_entries` leaves out a damaged entry and logs a warning, instead of refusing the whole history
- `ConfigChangeLog.get_entries` returns no entries for a limit of 0, instead of all of them
- A damaged file of link profiles, or a single profile of an unknown shape, no longer fails the request. The rest of
  the profiles stays and a warning is logged. An unreadable file is read again with the next request
- A damaged file of receiver type aliases no longer prevents the import of the package
- `FormSchemaGenerator` leaves out a parameter without a usable description, instead of failing the whole form.
  An option that has its default value is no longer reported as modified
- A form with more than 10 parameters keeps its sections by topic if the CCU WebUI defines only an order. Each section
  has that order
- A profile is only reported as active if at least one of its values is known
- `ConfigSession`: undo removes a parameter that had no value before, a value that is no number is no change, and a
  session keeps the last 1000 steps
- `ConfigSession.reset_to_defaults` only resets visible parameters that a user can change. Schedules are kept
- The climate schedule functions raise `ValueError` instead of `TypeError` for a device without a climate schedule,
  like the other schedule functions

# Version 2026.12.2 (2026-12-31)

- `build_change_diff` shows a changed text as `***`, because a text can be a code. With the new parameter
  `descriptions` the names of options (type ENUM) stay
- `import_configuration` refuses `NaN` and `Infinity`, and raises a `ValueError` for data that is nested too deeply
- `ProfileStore` loads profiles for a channel type without a path only
- The release is built from the tagged commit with pinned tools, after its tests have passed
- Add a security policy
- Bump `aiohomematic` to `>=2026.12.17` and `openccu-data` to `>=2026.12.14`

# Version 2026.12.1 (2026-12-30)

- Bump `openccu-data` to `>=2026.12.12` in `pyproject.toml` and `requirements.txt`. The link
  profiles cover every sender type of a receiver, so profiles are found for more direct links, and
  many texts are corrected
- Bump `aiohomematic` to `>=2026.12.16` in `pyproject.toml` and `requirements.txt`. 2026.12.15
  does not accept this `openccu-data`
- Bump `coverage` to `7.18.1` and `python-dotenv` to `1.2.5` in `requirements_test.txt`

# Version 2026.12.0 (2026-12-13)

- Bump `aiohomematic` to `>=2026.12.5` in `requirements.txt`
- The pre-commit hooks run the same ruff, codespell, yamllint and python-typing-update versions as
  `requirements_test_pre_commit.txt`

# Version 2026.11.1 (2026-11-05)

- Bump `aiohomematic` to `>=2026.11.3` in `pyproject.toml` and `requirements.txt`
- `get_climate_schedule`, `set_climate_schedule_weekday` and `set_climate_active_profile` use
  `Device.climate_week_profile_data_point`, so they reach the heating schedule of HmIP-WGT and
  HmIP-WGTC, which also have a switch schedule

# Version 2026.10.1 (2026-10-08)

- Bump `aiohomematic` to `>=2026.10.0` in `pyproject.toml` and `>=2026.10.4` in
  `requirements.txt`
- Bump `openccu-data` to `>=2026.9.0` in `pyproject.toml` and `>=2026.9.1` in
  `requirements.txt`
- Bump `pydantic` to `>=2.13.5` in `requirements.txt`
- Bump `ruff` to `0.16.10`, `prek` to `0.5.5`, `mypy` to `2.4.0`, `pylint` to `4.1.2`,
  `pylint-per-file-ignores` to `4.0.0`, `coverage` to `7.16.2` and `python-dotenv`
  to `1.2.4` in `requirements_test.txt`
- Bump `ruff` to `0.16.10` in `requirements_test_pre_commit.txt`
- Bump `ruff-pre-commit` to `v0.16.10` in `.pre-commit-config.yaml`
- Bump `softprops/action-gh-release` and `codecov/codecov-action` in the CI workflows

# Version 2026.8.1 (2026-08-28)

- Bump `aiohomematic` to `>=2026.8.5` in `pyproject.toml` and `requirements.txt`
- Mark the package as `Development Status :: 5 - Production/Stable` and add the
  `Intended Audience :: End Users/Desktop` classifier in `pyproject.toml`
- Bump `ruff` to `0.16.5`, `prek` to `0.5.0`, `mypy` to `2.3.1`, `pylint` to `4.0.7`,
  `coverage` to `7.15.4`, `python-dotenv` to `1.2.3` and `pip` to `26.2.1` in
  `requirements_test.txt`
- Bump `ruff-pre-commit` to `v0.16.5` in `.pre-commit-config.yaml`
- Bump `pypa/gh-action-pypi-publish` to `1.14.2` in the publish workflow

# Version 2026.8.0 (2026-08-01)

- Bump `aiohomematic` to `>=2026.8.0` and `openccu-data` to `>=2026.7.2` in
  `pyproject.toml` and `requirements.txt`

# Version 2026.5.0 (2026-05-29)

- Bump `aiohomematic` to `>=2026.5.10` and `openccu-data` to `>=2026.5.0` in
  `pyproject.toml` and `requirements.txt`
- Bump `ruff` to `0.15.15` in `requirements_test.txt`

# Version 2026.4.7 (2026-04-24)

- Adopt the new [openccu-data](https://github.com/sukramj/openccu-data) package
  (`>=2026.4.1`) as the source-of-truth for easymode link-profile data.
  `profile_store.py` now resolves both `_receiver_type_aliases.json` and per-receiver
  `<RECEIVER>.json.gz` files via `importlib.resources` from
  `openccu_data.data.profiles`, replacing the previous `aiohomematic_config.profiles`
  resource lookups.
- Drop the vendored `aiohomematic_config/profiles/` directory (~65 per-receiver
  link-profile files plus the alias map) — these are now distributed by `openccu-data`.
- Drop the `profiles/*` entries from `package-data` in `pyproject.toml`
  (only `py.typed` remains).
- Add `openccu-data>=2026.4.1` to `requirements.txt` and `pyproject.toml`.
  Public API is unchanged; consumers do not need to adapt. To regenerate the
  underlying CCU artifacts, work in the
  [openccu-data](https://github.com/sukramj/openccu-data) repository and publish
  a new release.

# Version 2026.4.6 (2026-04-22)

- Tighten code quality tooling by aligning ruff, mypy, pylint, bandit, and pytest configuration with the upstream `aiohomematic` and `home-assistant/core` projects
- Ruff: pin `required-version`, enable full `S`/`BLE`/`PTH`/`SLF`/`TID` suites, additional `B*`/`RUF*` rules, ban `async_timeout`/`pytz`/`tests` imports, lower McCabe complexity from 25 to 20
- MyPy: enable `strict_bytes`, additional error codes (`deprecated`, `possibly-undefined`, `unused-awaitable`), enforce `no_implicit_reexport` for the package, configure `pydantic-mypy` plugin
- Pylint: fail on informational messages, include `BaseException` in overgeneral exceptions, add ruff-covered disables to prevent double reporting
- Pytest: enable `asyncio_debug`, parallel execution via `-n auto`, and treat project-internal `DeprecationWarning`s as errors
- Bandit: switch `tests/bandit.yaml` from skip-list to explicit test whitelist
- Pre-commit: bump bandit to 1.9.4 and ruff-pre-commit to v0.15.11

# Version 2026.4.5 (2026-04-21)

- Fall back to the locale-aware "Other Settings" label for metadata parameter groups that have neither a `label_key` nor a populated `label` mapping, preventing raw group ids (e.g. `group_5`) from leaking to the UI

# Version 2026.4.4 (2026-04-18)

- Add `supported_schedule_fields` to `DeviceScheduleData` exposing the `ScheduleField`s the device advertises in its MASTER paramset description (sorted list of field names). Frontends can use this to hide non-functional inputs for devices like HmIP-DLD.
- Bump aiohomematic dependency to >=2026.4.16

# Version 2026.4.3 (2026-04-16)

- Fall back to `_MASTER` sender type metadata when no explicit `sender_type` is provided in `FormSchemaGenerator` and `ParameterGrouper`
- Use `get_ui_label_translation()` from aiohomematic for preset labels and group labels via `label_key`
- Bump aiohomematic dependency to >=2026.4.14

# Version 2026.4.2 (2026-04-11)

- Add `schedule_enabled` field to `DeviceScheduleData` for exposing the weekly program enable/disable state
- Add `set_schedule_enabled()` facade function to enable or disable the weekly program on a device
- Export `set_schedule_enabled` in public API

# Version 2026.4.1 (2026-04-09)

- Add `operations` field to `FormParameter` exposing the raw OPERATIONS bitfield from the paramset description

# Version 2026.4.0 (2026-04-08)

- Add receiver type alias resolution for channel types that share profiles (e.g. `OPTICAL_SIGNAL_RECEIVER` → `DIMMER_VIRTUAL_RECEIVER`, `SWITCH_TRANSCEIVER` → `SWITCH_VIRTUAL_RECEIVER`)
- Add `_receiver_type_aliases.json` extracted from CCU `linkHmIP_*.tcl` files
- Apply receiver type aliases in `ProfileStore` and `ParameterGrouper` for consistent profile and metadata lookup
- Add alias extraction to `parse_easymode_profiles.py` script
- Bump aiohomematic dependency to >=2026.4.3
- Update dev dependencies (mypy 1.20.0, pytest 9.0.3, ruff 0.15.9, pylint-per-file-ignores 3.2.1)
- Regenerate DIMMER_VIRTUAL_RECEIVER profile JSON

# Version 2026.3.5 (2026-03-28)

- Add `CrossValidationConstraint` model and `cross_validation` field on `FormSchema` for exposing cross-parameter validation rules to the frontend
- Add semantic parameter grouping from easymode `parameter_groups` metadata in `ParameterGrouper` with locale-aware labels and ungrouped fallback
- Bump aiohomematic dependency to >=2026.3.19

# Version 2026.3.4 (2026-03-24)

- Add easymode metadata enrichment to `FormSchemaGenerator`: conditional visibility (`visible_when`), option presets (`presets`, `allow_custom_value`), and subset membership (`subset_group_id`)
- Add `SubsetOption` and `SubsetGroup` models for combined parameter selection groups
- Add `sender_type` parameter to `FormSchemaGenerator.generate()` and `ParameterGrouper.group()`
- Add metadata-based parameter ordering in `ParameterGrouper` using easymode `parameter_order`
- Add cross-parameter validation via `validate_cross_parameters()` in `ConfigSession.validate()` and `ConfigSession.validate_changes()`
- Add `master_profile_store` module with `MasterProfileStore` and `ResolvedMasterProfile` for MASTER paramset easymode profiles
- Add index-based fallback for VALUE_LIST option label translation (easymode TCL stores options as numeric indices)
- Bump aiohomematic dependency to >=2026.3.14

# Version 2026.3.3 (2026-03-21)

- Add `is_hmip` parameter to `FormSchemaGenerator.generate()` to resolve channel types for HmIP-specific translation lookups (e.g., `SHUTTER_CONTACT` → `SHUTTER_CONTACT_HMIP`)
- Use `resolve_channel_type()` from aiohomematic for HmIP channel type resolution
- Bump aiohomematic dependency to >=2026.3.11

# Version 2026.3.2 (2026-03-06)

- **Python 3.14 minimum**: Dropped Python 3.13 support
- Remove `from __future__ import annotations` required import (no longer needed with Python 3.14)
- Bump aiohomematic dependency to >=2026.3.2
- Update all tool configurations (ruff, mypy, pylint) to target Python 3.14

# Version 2026.3.1 (2026-03-05)

- Add `device_active_profile_index` field to `ClimateScheduleData` for active profile index from device
- Fix pre-commit branch protection to use `main` instead of `master`
- Bump aiohomematic dependency to >=2026.3.1

# Version 2026.3.0 (2026-03-01)

- Follow TCL `source` includes to resolve profiles defined in shared files (e.g. `profiles.tcl`, `profilesTunableWhite.tcl`)
- Strip trailing TCL comments (`;#`) from constraint values
- Add profiles for new receiver types: `AUTO_RELOCK_TRANSCEIVER`, `DOOR_LOCK_TRANSCEIVER`, `UNIVERSAL_LIGHT_RECEIVER_LSC`, `UNIVERSAL_LIGHT_RECEIVER_RGB(W)`, `UNIVERSAL_LIGHT_RECEIVER_RGBW_DALI`, `UNIVERSAL_LIGHT_RECEIVER_TW`
- Regenerate all profile JSON files

# Version 2026.2.15 (2026-03-01)

- Handle TCL `[subst {...}]` wrappers in easymode profile constraint parsing
- Regenerate all profile JSON files with `[subst]` support

# Version 2026.2.14 (2026-02-28)

- Resolve TCL `$variable` references in easymode profile constraints (e.g. `$NOP`, `$RAMP_ON`)
- Add `.env` support to `parse_easymode_profiles.py` via `python-dotenv`
- Regenerate all profile JSON files with improved constraint parsing

# Version 2026.2.13 (2026-02-28)

- Fix URL-encoded umlauts in profile names and descriptions (`%D6` → `Ö`) by adding `urllib.parse.unquote()` before `html.unescape()`
- Fix profile matching to prefer most specific profile when multiple profiles match (highest fixed-constraint count wins)

# Version 2026.2.12 (2026-02-27)

- Add `device_icon` field to `FormSchema` with icon filename from CCU device database
- Use `get_device_icon()` from aiohomematic to resolve device model icons
- Bump aiohomematic dependency to >=2026.2.30

# Version 2026.2.11 (2026-02-27)

- Add `description` field to `FormParameter` with Markdown-formatted parameter help text
- Use `get_parameter_help()` from aiohomematic to populate help texts (locale-aware, with LINK prefix stripping)
- Bump aiohomematic dependency to >=2026.2.29

# Version 2026.2.10 (2026-02-24)

- Use prefix matching for `channel_address` filter in `ConfigChangeLog.get_entries()` to match all channels of a device

# Version 2026.2.9 (2026-02-22)

- Use `schedule_domain` property from aiohomematic instead of local heuristic
- Remove `_get_schedule_domain()` helper and `ScheduleType` import from `schedule_facade`

# Version 2026.2.8 (2026-02-21)

- Add `schedule_facade` module for schedule management in the configuration panel
- Add `ScheduleDeviceInfo`, `ClimateScheduleData`, `DeviceScheduleData` dataclasses
- Add `list_schedule_devices()` for discovering devices with schedule support
- Add `get_climate_schedule()` / `set_climate_schedule_weekday()` / `set_climate_active_profile()` for climate schedules
- Add `get_device_schedule()` / `set_device_schedule()` for generic device schedules
- Export all schedule facade types and functions in public API
- Fix table formatting in API docs

# Version 2026.2.7 (2026-02-19)

- **Breaking**: `ProfileStore.get_profiles()` and `ProfileStore.match_active_profile()` are now async
- Fix blocking `read_text` / `open` calls inside the async event loop (uses `asyncio.to_thread`)

# Version 2026.2.6 (2026-02-19)

- Add `change_log` module for tracking paramset configuration changes
- Add `ConfigChangeLog` class with FIFO-capped storage, filtering, and serialization
- Add `ConfigChangeEntry` frozen dataclass for immutable change records
- Add `build_change_diff()` helper for computing old/new value diffs
- Export `ConfigChangeLog`, `ConfigChangeEntry`, `build_change_diff` in public API
- Bump aiohomematic dependency to >=2026.2.20

# Version 2026.2.5 (2026-02-17)

- Add `link_param_metadata` module for classifying link paramset parameters
- Add `LinkParamCategory`, `KeypressGroup`, `TimeSelectorType` enums
- Add `LinkParamMeta`, `TimePreset` dataclasses
- Add `classify_link_parameter()` for SHORT/LONG grouping, time pair detection, and category classification
- Add `get_time_presets()`, `decode_time_value()`, `encode_time_value()` for time base/factor handling
- Add time preset tables for on/off, delay, and ramp durations (extracted from OCCU)
- Add `enrich_link_metadata` parameter to `FormSchemaGenerator.generate()`
- Add optional link metadata fields to `FormParameter`: `keypress_group`, `category`, `display_as_percent`, `has_last_value`, `hidden_by_default`, `time_pair_id`, `time_selector_type`, `time_presets`

# Version 2026.2.4 (2026-02-13)

- Add locale-aware section titles to `ParameterGrouper` (German translations)
- Add `LabelResolver.has_translation()` to check for upstream translation availability
- Filter parameters without CCU translation in `FormSchemaGenerator` (matches CCU WebUI easymode behavior)
- Always populate `option_labels` on VALUE_LIST parameters with humanized fallback
- Pass locale from `FormSchemaGenerator` to `ParameterGrouper`
- Bump aiohomematic dependency to >=2026.2.12

# Version 2026.2.3 (2026-02-13)

- Replace local translation files with upstream CCU translations from aiohomematic
- Add `channel_type` parameter to `LabelResolver.resolve()` for context-aware labels
- Add `option_labels` field on `FormParameter` for translated VALUE_LIST entries
- Add `model_description` and `channel_type_label` fields on `FormSchema`
- Add `model` and `sub_model` parameters to `FormSchemaGenerator.generate()`
- Remove `strings.json`, `translations/` directory, and `check_i18n_catalogs.py`

# Version 2026.2.2 (2026-02-11)

- Rename `device_type` to `model` in ExportedConfiguration to align with aiohomematic
- Fix linter and type checker compliance (ruff, mypy, pylint, bandit, yamllint)
- Use public API imports in tests

# Version 2026.2.1 (2026-02-11)

- Initial release
- FormSchemaGenerator: Generate UI form schemas from paramset descriptions
- ParameterGrouper: Group parameters into logical sections
- LabelResolver: Translate parameter IDs to human-readable labels (en/de)
- ConfigSession: Change tracking with undo/redo and validation
- ConfigExporter: Export/import device configurations as JSON
- WidgetType mapping: Type-aware widget selection
