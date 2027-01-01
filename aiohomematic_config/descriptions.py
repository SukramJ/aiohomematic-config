"""
Parameter descriptions of uncertain quality.

Public API of this module is defined by __all__.
"""

from collections.abc import Mapping
import inspect
from typing import Any, cast

from aiohomematic.const import ParameterData, ParameterType
from aiohomematic.parameter_tools import coerce_value


def get_usable_description(*, raw: Any) -> ParameterData | None:
    """
    Return a description this library can work with, or None if it does not say what the parameter is.

    aiohomematic passes the description of a LINK paramset on as the backend has sent it. One
    parameter must not cost all the others.
    """
    if (
        not isinstance(raw, Mapping)
        or not isinstance(raw.get("FLAGS", 0), int)
        or not isinstance(raw.get("OPERATIONS", 0), int)
    ):
        return None
    usable = dict(raw)
    if not isinstance(usable.get("UNIT", ""), str):
        usable["UNIT"] = ""
    if isinstance(value_list := usable.pop("VALUE_LIST", None), list | tuple):
        # The position is the value of an option, so none is left out
        usable["VALUE_LIST"] = ["" if option is None else str(option) for option in value_list]
    return cast(ParameterData, usable)


def get_comparable(*, parameter_data: ParameterData, value: Any) -> Any:
    """Return the index of an option, which backends give by name or by index, and other values as they are."""
    if parameter_data.get("TYPE") == ParameterType.ENUM:
        return coerce_value(parameter_data=parameter_data, value=value)
    return value


__all__ = tuple(
    sorted(
        name
        for name, obj in globals().items()
        if not name.startswith("_")
        and (name.isupper() or inspect.isfunction(obj) or inspect.isclass(obj))
        and getattr(obj, "__module__", __name__) == __name__
    )
)
