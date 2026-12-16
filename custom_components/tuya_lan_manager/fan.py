"""Local fans (Tuya fan regulators and similar devices).

Usually one switch DP, one integer speed DP with a small range (1..5 here) and,
on fan regulators, a child lock DP that is exposed as a configuration switch by
entity_map. Local control is tried first; while the LAN link is down the cloud
state is shown and commands go through the cloud.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import TuyaLocalEntity
from .entity_map import fan_percentage_to_speed, fan_speed_percentage


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    hub = entry.runtime_data
    async_add_entities(
        TuyaLocalFan(hub, rt, desc) for rt in hub.runtimes.values() for desc in rt.descs if desc.platform == "fan"
    )


class TuyaLocalFan(TuyaLocalEntity, FanEntity):
    _attr_supported_features = FanEntityFeature.TURN_ON | FanEntityFeature.TURN_OFF

    def __init__(self, hub, rt, desc) -> None:
        super().__init__(hub, rt, desc)
        self._switch = desc.extra.get("switch")
        self._speed = desc.extra.get("speed")
        if self._speed:
            self._attr_supported_features |= FanEntityFeature.SET_SPEED
            low, high = self._speed[2], self._speed[3]
            self._attr_speed_count = max(1, high - low + 1)

    def _get(self, code: str, dp: str | None) -> Any:
        """Local value when we have it, else the cloud's."""
        if self.rt.connected and dp and dp in self.rt.dps:
            return self.rt.dps[dp]
        if self._cloud_device is not None:
            value = (getattr(self._cloud_device, "status", None) or {}).get(code)
            if value is not None:
                return value
        return self.rt.dps.get(dp) if dp else None

    @property
    def is_on(self) -> bool | None:
        if not self._switch:
            if self._speed:
                value = self._get(self._speed[0], self._speed[1])
                return None if value is None else bool(value)
            return None
        value = self._get(*self._switch)
        return None if value is None else bool(value)

    @property
    def percentage(self) -> int | None:
        if not self._speed:
            return None
        code, dp, low, high = self._speed
        value = self._get(code, dp)
        if value is None:
            return None
        return fan_speed_percentage(value, low, high)

    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,
        **kwargs: Any,
    ) -> None:
        items: list[tuple[str, str | None, Any, Any]] = []
        if self._switch:
            items.append((self._switch[0], self._switch[1], True, True))
        if percentage is not None and percentage > 0 and self._speed:
            code, dp, low, high = self._speed
            value = fan_percentage_to_speed(percentage, low, high)
            items.append((code, dp, value, value))
        if items:
            await self.hub.async_send_many(self.rt, items)

    async def async_turn_off(self, **kwargs: Any) -> None:
        if self._switch:
            await self.hub.async_send_many(self.rt, [(self._switch[0], self._switch[1], False, False)])

    async def async_set_percentage(self, percentage: int) -> None:
        if percentage <= 0:
            await self.async_turn_off()
            return
        await self.async_turn_on(percentage=percentage)
