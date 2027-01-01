"""Configuration change log for tracking paramset modifications."""

from collections.abc import Mapping
from dataclasses import asdict, dataclass, fields
from datetime import UTC, datetime
import logging
from typing import Any, Final

from aiohomematic.const import ParameterData, ParameterType

_LOGGER: Final = logging.getLogger(__name__)

DEFAULT_MAX_ENTRIES: Final = 500
# Stands for a text in a change diff
HIDDEN_VALUE: Final = "***"


def build_change_diff(
    *,
    old_values: dict[str, Any],
    new_values: dict[str, Any],
    descriptions: Mapping[str, ParameterData] | None = None,
) -> dict[str, dict[str, Any]]:
    """
    Build a change diff between old and new paramset values.

    A text can be a code, so the diff only shows that it was changed. The name of an option
    (type ENUM) stays, which needs the descriptions of the paramset.
    """
    changes: dict[str, dict[str, Any]] = {}
    for param, new_val in new_values.items():
        if (old_val := old_values.get(param)) != new_val:
            is_option = (descriptions or {}).get(param, {}).get("TYPE") == ParameterType.ENUM
            changes[param] = {
                "old": _get_loggable_value(value=old_val, is_option=is_option),
                "new": _get_loggable_value(value=new_val, is_option=is_option),
            }
    return changes


def _get_loggable_value(*, value: Any, is_option: bool) -> Any:
    """Return numbers, switching states and options as they are, and a mark for everything else."""
    return value if is_option or value is None or isinstance(value, bool | int | float) else HIDDEN_VALUE


@dataclass(frozen=True, slots=True)
class ConfigChangeEntry:
    """A single configuration change record."""

    timestamp: str
    entry_id: str
    interface_id: str
    channel_address: str
    device_name: str
    device_model: str
    paramset_key: str
    changes: dict[str, dict[str, Any]]
    source: str


def _get_entry(*, raw: Any) -> ConfigChangeEntry | None:
    """Return the entry of a serialized dict, or None if it has another shape. Missing fields are empty."""
    if not isinstance(raw, dict):
        return None
    changes = raw.get("changes", {})
    texts = {field.name: raw.get(field.name, "") for field in fields(ConfigChangeEntry) if field.name != "changes"}
    if (
        not isinstance(changes, dict)
        or not all(isinstance(change, dict) for change in changes.values())
        or not all(isinstance(text, str) for text in texts.values())
    ):
        return None
    return ConfigChangeEntry(changes=changes, **texts)


class ConfigChangeLog:
    """FIFO-capped log of configuration change entries."""

    __slots__ = ("_entries", "_max_entries")

    def __init__(self, *, max_entries: int = DEFAULT_MAX_ENTRIES) -> None:
        """Initialize the change log."""
        self._max_entries: Final = max_entries
        self._entries: list[ConfigChangeEntry] = []

    @property
    def max_entries(self) -> int:
        """Return the maximum number of entries."""
        return self._max_entries

    def add(
        self,
        *,
        entry_id: str,
        interface_id: str,
        channel_address: str,
        device_name: str,
        device_model: str,
        paramset_key: str,
        changes: dict[str, dict[str, Any]],
        source: str,
    ) -> ConfigChangeEntry:
        """Add a new change entry to the log."""
        entry = ConfigChangeEntry(
            timestamp=datetime.now(tz=UTC).isoformat(),
            entry_id=entry_id,
            interface_id=interface_id,
            channel_address=channel_address,
            device_name=device_name,
            device_model=device_model,
            paramset_key=paramset_key,
            changes=changes,
            source=source,
        )
        self._entries.append(entry)
        if len(self._entries) > self._max_entries:
            self._entries = self._entries[-self._max_entries :]
        return entry

    def clear_by_entry_id(self, *, entry_id: str) -> int:
        """Clear entries matching the given entry_id."""
        original_count = len(self._entries)
        self._entries = [e for e in self._entries if e.entry_id != entry_id]
        return original_count - len(self._entries)

    def get_entries(
        self,
        *,
        entry_id: str = "",
        channel_address: str = "",
        limit: int = 50,
    ) -> tuple[list[ConfigChangeEntry], int]:
        """Return filtered entries (most recent first) and total count."""
        filtered = self._entries
        if entry_id:
            filtered = [e for e in filtered if e.entry_id == entry_id]
        if channel_address:
            filtered = [e for e in filtered if e.channel_address.startswith(channel_address)]
        total = len(filtered)
        result = list(reversed(filtered[-limit:])) if limit > 0 else []
        return result, total

    def load_entries(self, *, raw_entries: Any) -> None:
        """
        Load entries from serialized dicts (replaces existing).

        They come from a file, so their shape is not certain. An entry that is of no use is left out, so that it does not make
        the others, and every later change, unavailable.
        """
        if not isinstance(raw_entries, list):
            _LOGGER.warning("The stored change history is no list and is discarded")  # i18n-log: ignore
            self._entries = []
            return
        loaded = [entry for raw in raw_entries if (entry := _get_entry(raw=raw)) is not None]
        if len(loaded) < len(raw_entries):
            # i18n-log: ignore-next
            _LOGGER.warning("Left out %i damaged entries of the change history", len(raw_entries) - len(loaded))
        self._entries = loaded[-self._max_entries :]

    def to_dicts(self) -> list[dict[str, Any]]:
        """Serialize all entries for persistence."""
        return [asdict(e) for e in self._entries]
