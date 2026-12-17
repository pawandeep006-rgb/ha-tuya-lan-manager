"""Local sensors (power, current, voltage, energy)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import RestoreSensor, SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import TuyaLocalEntity
from .entity_map import scaled


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    hub = entry.runtime_data
    entities: list[SensorEntity] = []
    for rt in hub.runtimes.values():
        for desc in rt.descs:
            if desc.platform != "sensor":
                continue
            cls = TuyaLocalEnergySensor if desc.code == "add_ele" else TuyaLocalSensor
            entities.append(cls(hub, rt, desc))
    async_add_entities(entities)


class TuyaLocalSensor(TuyaLocalEntity, SensorEntity):
    def __init__(self, hub, rt, desc) -> None:
        super().__init__(hub, rt, desc)
        self._attr_device_class = SensorDeviceClass(desc.device_class) if desc.device_class else None
        self._attr_native_unit_of_measurement = desc.unit
        self._attr_state_class = SensorStateClass(desc.state_class) if desc.state_class else None
        if desc.extra.get("enum"):
            self._attr_options = list(desc.extra.get("options") or [])

    @property
    def native_value(self) -> float | str | None:
        if self.desc.extra.get("enum"):
            raw = self.raw_value()
            if raw is None or raw == "":
                return None
            value = str(raw)
            options = self.desc.extra.get("options") or []
            return value if not options or value in options else None
        return scaled(self.desc, self.raw_value())


class TuyaLocalEnergySensor(TuyaLocalEntity, RestoreSensor):
    """Tuya's add_ele is the energy added since the last report (it resets).

    We accumulate it into a real meter reading: increases are added; a drop means
    the device reset its counter, so the new value itself is added.
    """

    def __init__(self, hub, rt, desc) -> None:
        super().__init__(hub, rt, desc)
        self._attr_device_class = SensorDeviceClass.ENERGY
        self._attr_native_unit_of_measurement = "kWh"
        self._attr_state_class = SensorStateClass.TOTAL_INCREASING
        self._attr_suggested_display_precision = 3
        self._total = 0.0
        self._last_raw: float | None = None

    async def async_added_to_hass(self) -> None:
        last = await self.async_get_last_sensor_data()
        if last and last.native_value is not None:
            try:
                self._total = float(last.native_value)
            except (TypeError, ValueError):
                self._total = 0.0
        state = await self.async_get_last_state()
        if state and state.attributes.get("last_add_ele") is not None:
            self._last_raw = float(state.attributes["last_add_ele"])
        await super().async_added_to_hass()
        self._accumulate()

    def _accumulate(self) -> None:
        if not self.rt.connected:
            return  # only count what we see locally, so nothing is counted twice
        value = scaled(self.desc, self.rt.dps.get(self.desc.dp_id))
        if value is None:
            return
        if self._last_raw is None:
            self._last_raw = value
            return
        if value >= self._last_raw:
            self._total += value - self._last_raw
        else:
            self._total += value
        self._last_raw = value

    @callback
    def _async_refresh(self) -> None:
        self._accumulate()
        super()._async_refresh()

    @property
    def native_value(self) -> float:
        return round(self._total, 3)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {**super().extra_state_attributes, "last_add_ele": self._last_raw}
