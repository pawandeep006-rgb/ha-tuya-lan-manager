"""Event entities (doorbell rings and unlock events) from Tuya DPs."""

from __future__ import annotations

from typing import Any

from homeassistant.components.event import EventDeviceClass, EventEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import TuyaLocalEntity
from .entity_map import match_event_source


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    hub = entry.runtime_data
    entities: list[EventEntity] = []
    for rt in hub.runtimes.values():
        for desc in rt.descs:
            if desc.platform == "event":
                entities.append(TuyaLocalEvent(hub, rt, desc))
    async_add_entities(entities)


class TuyaLocalEvent(TuyaLocalEntity, EventEntity):
    """Every reported live DP update for a trigger DP fires an event.

    A doorbell DP fires "ring" when it is reported as true; the unlock event
    watches the lock's unlock counters and reports the method that was used.
    The initial full poll never fires an event (sticky flags in the cloud state
    would otherwise look like a new ring after every restart).
    """

    def __init__(self, hub, rt, desc) -> None:
        super().__init__(hub, rt, desc)
        self._sources: list[dict[str, Any]] = list(desc.extra.get("sources") or [])
        self._attr_event_types = list(desc.extra.get("event_types") or [])
        if desc.device_class:
            try:
                self._attr_device_class = EventDeviceClass(desc.device_class)
            except ValueError:
                self._attr_device_class = None

    def _handle_update(self, changed: frozenset[str] | None) -> None:
        if not changed:
            return
        values = {
            source["code"]: self.raw_for(source["code"], source.get("dp_id"))
            for source in self._sources
        }
        matched = match_event_source(self._sources, changed, values)
        if matched is None:
            return
        event_type, code, value = matched
        self._trigger_event(
            event_type,
            {"tuya_dp_code": code, "tuya_value": value},
        )
