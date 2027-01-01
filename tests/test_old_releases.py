"""What released versions have stored is read by this one, and damaged data do not take the rest along."""

import json
from pathlib import Path
from typing import Any

import pytest

from aiohomematic_config import ConfigChangeLog, import_configuration

_RELEASES: dict[str, dict[str, Any]] = json.loads(
    (Path(__file__).parent / "fixtures" / "old_releases.json").read_text(encoding="utf-8")
)["releases"]


@pytest.mark.parametrize("release", list(_RELEASES))
def test_exported_file(release: str) -> None:
    """A file a user has exported with any release can be imported."""
    config = import_configuration(json_data=_RELEASES[release]["export"])
    assert config.model == "M"
    assert config.values == {"A": 1, "B": 1.5, "C": True, "D": "x", "E": None}


@pytest.mark.parametrize("release", [release for release, data in _RELEASES.items() if data["log"]])
def test_change_history(release: str) -> None:
    """The stored history of a release is read and stored again without a change."""
    log = ConfigChangeLog()
    log.load_entries(raw_entries=_RELEASES[release]["log"])
    assert log.get_entries()[1] == 1
    assert log.to_dicts() == _RELEASES[release]["log"]


@pytest.mark.parametrize(
    "damaged",
    [None, "text", [], {"timestamp": None}, {"changes": None}, {"changes": {"P": 1}}, {"channel_address": 1}],
)
def test_damaged_entry(damaged: Any) -> None:
    """One entry that is of no use does not make the whole history unreadable."""
    log = ConfigChangeLog()
    log.load_entries(raw_entries=[{"entry_id": "first"}, damaged, {"entry_id": "last"}])
    entries, total = log.get_entries(channel_address="")
    assert total == 2
    assert [entry.entry_id for entry in entries] == ["last", "first"]


@pytest.mark.parametrize("stored", [{"entries": []}, "text", 1, None])
def test_history_of_another_shape(stored: Any) -> None:
    """A store that holds no list is an empty history."""
    log = ConfigChangeLog()
    log.load_entries(raw_entries=stored)
    assert log.to_dicts() == []


def test_no_entries_wanted() -> None:
    """A limit of 0 returns no entry, but the number of them."""
    log = ConfigChangeLog()
    log.load_entries(raw_entries=[{}, {}])
    assert log.get_entries(limit=0) == ([], 2)
