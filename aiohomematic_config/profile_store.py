"""Load and query easymode profile definitions."""

import asyncio
import gzip
import html
from importlib.resources import files
import json
import logging
import math
import re
from typing import Any, Final
from urllib.parse import unquote
import zlib

from pydantic import ValidationError

from aiohomematic_config.const import DEFAULT_LOCALE
from aiohomematic_config.profile_data import ChannelProfileSet, ProfileDef, ProfileParamConstraint, ResolvedProfile

_LOGGER: Final = logging.getLogger(__name__)

# A channel type comes from the backend and becomes part of a file name. It can contain brackets,
# e.g. UNIVERSAL_LIGHT_RECEIVER_RGB(W), but no path.
_CHANNEL_TYPE_PATTERN: Final = re.compile(r"[^/\\\0]{1,64}")


def _load_receiver_type_aliases() -> dict[str, str]:
    """Load receiver type aliases from the openccu-data package."""
    try:
        data_file = files("openccu_data.data.profiles").joinpath("_receiver_type_aliases.json")
        aliases = json.loads(data_file.read_text(encoding="utf-8"))
    except (OSError, ModuleNotFoundError, ValueError) as err:
        # i18n-log: ignore-next
        _LOGGER.warning("The receiver type aliases of openccu-data are not available: %r", err)
        return {}
    if not isinstance(aliases, dict):
        _LOGGER.warning("The receiver type aliases of openccu-data are damaged")  # i18n-log: ignore
        return {}
    return {alias: target for alias, target in aliases.items() if isinstance(target, str)}


_RECEIVER_TYPE_ALIASES: dict[str, str] = _load_receiver_type_aliases()


class ProfileStore:
    """Load and query easymode profile definitions."""

    __slots__ = ("_cache",)

    def __init__(self) -> None:
        """Initialize the profile store."""
        self._cache: dict[str, dict[str, ChannelProfileSet]] = {}

    async def get_profiles(
        self,
        *,
        receiver_channel_type: str,
        sender_channel_type: str,
        locale: str = DEFAULT_LOCALE,
    ) -> list[ResolvedProfile] | None:
        """Return resolved profiles for a channel type pair, or None if unavailable."""
        profile_set = await self._load_profile_set(
            receiver_channel_type=receiver_channel_type,
            sender_channel_type=sender_channel_type,
        )
        if profile_set is None:
            return None

        return [_resolve_profile(profile=p, locale=locale) for p in profile_set.profiles]

    async def match_active_profile(
        self,
        *,
        receiver_channel_type: str,
        sender_channel_type: str,
        current_values: dict[str, Any],
    ) -> int:
        """
        Return the ID of the currently active profile (0 = Expert fallback).

        When multiple profiles match, the most specific one wins.
        Specificity is determined by the number of "fixed" constraints.
        """
        profile_set = await self._load_profile_set(
            receiver_channel_type=receiver_channel_type,
            sender_channel_type=sender_channel_type,
        )
        if profile_set is None:
            return 0

        best_id = 0
        best_score: float = -math.inf

        for profile in profile_set.profiles:
            if profile.id == 0 or not profile.params:
                continue
            if (
                _matches_profile(params=profile.params, current_values=current_values)
                and (score := _profile_specificity(params=profile.params)) > best_score
            ):
                best_score = score
                best_id = profile.id

        return best_id

    async def _load_profile_set(
        self,
        *,
        receiver_channel_type: str,
        sender_channel_type: str,
    ) -> ChannelProfileSet | None:
        """Load profile set from JSON, with caching."""
        effective_type = _RECEIVER_TYPE_ALIASES.get(receiver_channel_type, receiver_channel_type)
        if (profile_sets := self._cache.get(effective_type)) is None:
            profile_sets = await asyncio.to_thread(
                _load_receiver_profiles,
                receiver_channel_type=effective_type,
            )
            if profile_sets is None:
                return None
            self._cache[effective_type] = profile_sets
        return profile_sets.get(sender_channel_type)


def _load_receiver_profiles(
    *,
    receiver_channel_type: str,
) -> dict[str, ChannelProfileSet] | None:
    """
    Load all sender profiles for a receiver type from the openccu-data package.

    Return None if the file is damaged, so that it is read again after a repair.
    """
    if not _CHANNEL_TYPE_PATTERN.fullmatch(receiver_channel_type):
        return {}
    try:
        data_file = files("openccu_data.data.profiles").joinpath(f"{receiver_channel_type}.json.gz")
        raw = json.loads(gzip.decompress(data_file.read_bytes()).decode("utf-8"))
    except FileNotFoundError, ModuleNotFoundError:
        return {}
    except (OSError, EOFError, zlib.error, ValueError) as err:
        # i18n-log: ignore-next
        _LOGGER.warning("The link profiles %s.json.gz of openccu-data are damaged: %r", receiver_channel_type, err)
        return None
    if not isinstance(raw, dict):
        # i18n-log: ignore-next
        _LOGGER.warning("The link profiles %s.json.gz of openccu-data are damaged", receiver_channel_type)
        return None

    return {
        sender_type: profile_set
        for sender_type, sender_data in raw.items()
        if (profile_set := _get_profile_set(sender_data=sender_data)) is not None
    }


def _get_profile_set(*, sender_data: Any) -> ChannelProfileSet | None:
    """
    Return the profiles of a sender type, or None if there is none of a known shape.

    A profile of an unknown shape is left out as a whole: with only the constraints that are
    understood it would match other values than it means.
    """
    raw_profiles = sender_data.get("profiles") if isinstance(sender_data, dict) else None
    if not isinstance(raw_profiles, list):
        return None
    profiles: list[ProfileDef] = []
    for raw_profile in raw_profiles:
        try:
            profiles.append(ProfileDef.model_validate(raw_profile))
        except ValidationError as err:
            # i18n-log: ignore-next
            _LOGGER.warning("Left out a link profile of openccu-data with an unknown shape: %s", err)
    return ChannelProfileSet(profiles=profiles) if profiles or not raw_profiles else None


def _matches_profile(
    *,
    params: dict[str, ProfileParamConstraint],
    current_values: dict[str, Any],
) -> bool:
    """Check if current values match all profile constraints. Without a value to compare there is no match."""
    if all(current_values.get(param_id) is None for param_id in params):
        return False
    for param_id, constraint in params.items():
        if (current := current_values.get(param_id)) is None:
            continue

        try:
            current_num = float(current)
        except ValueError, TypeError:
            return False

        if constraint.constraint_type == "fixed":
            if constraint.value is not None and current_num != constraint.value:
                return False
        elif constraint.constraint_type == "list":
            if constraint.values is not None and current_num not in constraint.values:
                return False
        elif (
            constraint.constraint_type == "range"
            and constraint.min_value is not None
            and constraint.max_value is not None
            and not (constraint.min_value <= current_num <= constraint.max_value)
        ):
            return False
    return True


def _profile_specificity(*, params: dict[str, ProfileParamConstraint]) -> int:
    """
    Score a profile by how specific its constraints are.

    A profile with only "fixed" constraints is more specific than one with
    "list" or "range" constraints. Non-fixed constraints are penalized
    heavily so that an all-fixed profile always wins over one with loose
    constraints, regardless of the total number of parameters.
    """
    fixed_count = 0
    loose_count = 0
    for constraint in params.values():
        if constraint.constraint_type == "fixed":
            fixed_count += 1
        else:
            loose_count += 1
    return fixed_count - loose_count * 100


def _resolve_profile(*, profile: ProfileDef, locale: str) -> ResolvedProfile:
    """Resolve a profile definition to a locale-specific representation."""
    editable: list[str] = []
    fixed: dict[str, float] = {}
    defaults: dict[str, float] = {}

    for param_id, constraint in profile.params.items():
        if constraint.constraint_type == "range":
            editable.append(param_id)
            if constraint.default is not None:
                defaults[param_id] = constraint.default
        elif constraint.constraint_type == "fixed" and constraint.value is not None:
            fixed[param_id] = constraint.value

    raw_name = profile.name.get(locale) or profile.name.get("en", f"Profile {profile.id}")
    raw_description = profile.description.get(locale) or profile.description.get("en", "")

    return ResolvedProfile(
        id=profile.id,
        name=html.unescape(unquote(raw_name, encoding="iso-8859-1")),
        description=html.unescape(unquote(raw_description, encoding="iso-8859-1")),
        editable_params=editable,
        fixed_params=fixed,
        default_values=defaults,
    )
