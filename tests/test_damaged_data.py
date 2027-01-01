"""Damaged data cost the part that is damaged, never the form, the profiles or the session as a whole."""

import gzip
import json
import math
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

from aiohomematic.const import Flag, Operations, ParameterType
import pytest

from aiohomematic_config import (
    ConfigSession,
    FormSchemaGenerator,
    ProfileStore,
    get_climate_schedule,
    set_climate_active_profile,
)
from aiohomematic_config.profile_store import _load_receiver_type_aliases

_GOOD_PROFILE: dict[str, Any] = {
    "id": 1,
    "name": {"en": "On"},
    "description": {},
    "params": {"P": {"constraint_type": "fixed", "value": 1}},
}
_GOOD_FILE = gzip.compress(json.dumps({"S": {"profiles": [_GOOD_PROFILE]}}).encode())


def _description(**kwargs: Any) -> dict[str, Any]:
    return {
        "TYPE": ParameterType.FLOAT,
        "OPERATIONS": Operations.READ | Operations.WRITE,
        "FLAGS": Flag.VISIBLE,
        "MIN": 0.0,
        "MAX": 10.0,
        "DEFAULT": 1.0,
        "UNIT": "s",
        **kwargs,
    }


@pytest.mark.parametrize(
    "content",
    [
        b"",
        b"no gzip",
        _GOOD_FILE[:-12],
        _GOOD_FILE[:14] + b"\xff\xff\xff" + _GOOD_FILE[17:],
        gzip.compress(b"{"),
        gzip.compress(b"\xff\xfe"),
        gzip.compress(b"[]"),
        gzip.compress(b"null"),
    ],
)
async def test_damaged_profile_file(content: bytes, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """A damaged file means no profiles, and is read again once it is repaired."""
    store = ProfileStore()
    with patch("aiohomematic_config.profile_store.files", return_value=tmp_path):
        (tmp_path / "R.json.gz").write_bytes(content)
        assert await store.get_profiles(receiver_channel_type="R", sender_channel_type="S") is None
        assert "R.json.gz" in caplog.text
        (tmp_path / "R.json.gz").write_bytes(_GOOD_FILE)
        profiles = await store.get_profiles(receiver_channel_type="R", sender_channel_type="S")
    assert profiles is not None
    assert [profile.id for profile in profiles] == [1]


async def test_one_invalid_profile(tmp_path: Path) -> None:
    """Profiles of an unknown shape are left out, the others of the file stay."""
    unknown = _GOOD_PROFILE | {"id": 2, "params": {"P": {"constraint_type": "new", "value": 1}}}
    data = {
        "S": {"profiles": [_GOOD_PROFILE, unknown, {"id": "x"}, None]},
        "T": {"profiles": None},
        "U": None,
        "V": {"profiles": [_GOOD_PROFILE]},
    }
    (tmp_path / "R.json.gz").write_bytes(gzip.compress(json.dumps(data).encode()))
    store = ProfileStore()
    with patch("aiohomematic_config.profile_store.files", return_value=tmp_path):
        for sender, expected in {"S": [1], "T": None, "U": None, "V": [1]}.items():
            profiles = await store.get_profiles(receiver_channel_type="R", sender_channel_type=sender)
            assert (None if profiles is None else [profile.id for profile in profiles]) == expected


@pytest.mark.parametrize(
    ("content", "expected"),
    [(b"\xff\xfe", {}), (b"{", {}), (b"[]", {}), (b"null", {}), (b'{"A": "B", "C": 1}', {"A": "B"})],
)
def test_damaged_aliases(content: bytes, expected: dict[str, str], tmp_path: Path) -> None:
    """The aliases are loaded with the package, which has to be usable without them."""
    (tmp_path / "_receiver_type_aliases.json").write_bytes(content)
    with patch("aiohomematic_config.profile_store.files", return_value=tmp_path):
        assert _load_receiver_type_aliases() == expected


async def test_no_value_is_no_active_profile() -> None:
    """A link without values has no active profile."""
    kwargs = {"receiver_channel_type": "SWITCH_VIRTUAL_RECEIVER", "sender_channel_type": "KEY_TRANSCEIVER"}
    assert await ProfileStore().get_profiles(**kwargs)
    assert await ProfileStore().match_active_profile(**kwargs, current_values={}) == 0


@pytest.mark.parametrize(
    "description",
    [
        None,
        "text",
        _description(OPERATIONS=None),
        _description(OPERATIONS="7"),
        _description(FLAGS=None),
        _description(FLAGS="1"),
    ],
)
def test_unusable_description(description: Any) -> None:
    """A parameter without a usable description is left out, the others stay."""
    schema = FormSchemaGenerator().generate(
        descriptions={"BAD": description, "GOOD": _description()}, current_values={}, require_translation=False
    )
    assert [param.id for section in schema.sections for param in section.parameters] == ["GOOD"]


@pytest.mark.parametrize(
    ("description", "unit", "options"),
    [
        (_description(UNIT=None), "", None),
        (_description(UNIT=1), "", None),
        (_description(VALUE_LIST=None), "s", None),
        (_description(TYPE=ParameterType.ENUM, VALUE_LIST=1), "s", None),
        (_description(TYPE=ParameterType.ENUM, VALUE_LIST=["A", None, 2]), "s", ["A", "", "2"]),
    ],
)
def test_odd_description(description: Any, unit: str, options: list[str] | None) -> None:
    """An odd unit or list of options does not cost the form, and every option keeps its position."""
    schema = FormSchemaGenerator().generate(
        descriptions={"ODD": description, "GOOD": _description()}, current_values={"ODD": 1}, require_translation=False
    )
    params = {param.id: param for section in schema.sections for param in section.parameters}
    assert set(params) == {"ODD", "GOOD"}
    assert params["ODD"].unit == unit
    assert params["ODD"].options == options


@pytest.mark.parametrize(
    ("default", "value", "modified"),
    [("A", 0, False), ("A", "A", False), (0, "A", False), ("A", 1, True), (1, 0, True)],
)
def test_modified_option(default: Any, value: Any, modified: bool) -> None:
    """The default of an option is its name or its index, and so is the value."""
    schema = FormSchemaGenerator().generate(
        descriptions={"P": _description(TYPE=ParameterType.ENUM, VALUE_LIST=["A", "B"], DEFAULT=default)},
        current_values={"P": value},
        require_translation=False,
    )
    assert schema.sections[0].parameters[0].modified is modified


def test_session_undo_of_an_absent_parameter() -> None:
    """Undo removes a parameter that the device has not reported, redo sets it again."""
    session = ConfigSession(descriptions={"P": _description()}, initial_values={})
    session.set(parameter="P", value=5.0)
    assert session.undo()
    assert not session.is_dirty
    assert session.validate() == {}
    assert session.redo()
    assert session.get_changes() == {"P": 5.0}


def test_session_set_none_on_an_absent_parameter() -> None:
    """A parameter that the device has not reported has no value, so None is no change."""
    session = ConfigSession(descriptions={"P": _description()}, initial_values={})
    session.set(parameter="P", value=None)
    assert not session.can_undo
    assert not session.is_dirty


def test_session_nan_is_no_change() -> None:
    """A value of the device that is no number is not written back."""
    session = ConfigSession(
        descriptions={"P": _description(), "Q": _description()}, initial_values={"P": math.nan, "Q": 1.0}
    )
    assert session.get_changes() == {}
    session.set(parameter="Q", value=2.0)
    assert session.get_changes() == {"Q": 2.0}


def test_session_reset_to_defaults_leaves_the_rest_alone() -> None:
    """Only what the form shows and a user can change is reset, and an option that is the default stays."""
    session = ConfigSession(
        descriptions={
            "SHOWN": _description(),
            "OPTION": _description(TYPE=ParameterType.ENUM, VALUE_LIST=["A", "B"], DEFAULT="A"),
            "READ_ONLY": _description(OPERATIONS=Operations.READ),
            "INTERNAL": _description(FLAGS=Flag.VISIBLE | Flag.INTERNAL),
            "P1_ENDTIME_MONDAY_1": _description(),
            "01_WP_LEVEL": _description(),
        },
        initial_values={
            "SHOWN": 5.0,
            "OPTION": 0,
            "READ_ONLY": 5.0,
            "INTERNAL": 5.0,
            "P1_ENDTIME_MONDAY_1": 5.0,
            "01_WP_LEVEL": 5.0,
        },
    )
    session.reset_to_defaults()
    assert session.get_changes() == {"SHOWN": 1.0}


def test_session_reset_to_defaults_with_odd_data() -> None:
    """One parameter that cannot be reset does not keep the others from it."""
    session = ConfigSession(
        descriptions={
            "TEXT_FLAGS": _description(FLAGS="1"),
            "NO_FLAGS": _description(FLAGS=None),
            "NAN": _description(TYPE=ParameterType.INTEGER, DEFAULT=1),
            "FRACTION": _description(TYPE=ParameterType.INTEGER, DEFAULT=1),
            "GOOD": _description(),
        },
        initial_values={"TEXT_FLAGS": 5.0, "NO_FLAGS": 5.0, "NAN": math.nan, "FRACTION": 1.9, "GOOD": 5.0},
    )
    session.reset_to_defaults()
    assert session.get_changes() == {"NAN": 1, "FRACTION": 1, "GOOD": 1.0}


def test_session_set_nan_again() -> None:
    """Setting a value that is no number once more is no change either."""
    session = ConfigSession(descriptions={"P": _description()}, initial_values={"P": math.nan})
    session.set(parameter="P", value=math.nan)
    assert not session.can_undo
    assert session.get_changed_parameters() == {}


def test_session_undo_steps_are_limited() -> None:
    """The steps of a session that stays open do not grow without end."""
    session = ConfigSession(descriptions={"P": _description()}, initial_values={"P": 0})
    for value in range(1, 3001):
        session.set(parameter="P", value=value)
    steps = 0
    while session.undo():
        steps += 1
    assert steps == 1000


async def test_schedule_of_another_device() -> None:
    """A device without climate schedule gives the same error as one without any schedule."""
    device = MagicMock(climate_week_profile_data_point=None)
    with pytest.raises(ValueError, match="climate"):
        await get_climate_schedule(device=device)
    with pytest.raises(ValueError, match="climate"):
        set_climate_active_profile(device=device, profile="P1")
