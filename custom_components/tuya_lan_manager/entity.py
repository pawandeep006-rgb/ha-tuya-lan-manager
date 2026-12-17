"""Base class for locally controlled entities."""

from __future__ import annotations

from typing import Any

from homeassistant.const import EntityCategory
from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity

from .const import DOMAIN
from .entity_map import EntityDesc
from .hub import DeviceRuntime, LocalManagerHub, signal_update
from .takeover import ensure_labels, local_unique_id


def device_info(rt: DeviceRuntime) -> DeviceInfo:
    dev = rt.device
    # Our own device (created in hub._async_mirror_device before the platforms load)
    return DeviceInfo(
        identifiers={(DOMAIN, dev["id"])},
        name=dev["name"],
        manufacturer="Tuya",
        model=dev.get("product_name"),
    )


class TuyaLocalEntity(Entity):
    """Reads local DPs; falls back to the cloud state while the local link is down."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, hub: LocalManagerHub, rt: DeviceRuntime, desc: EntityDesc) -> None:
        self.hub = hub
        self.rt = rt
        self.desc = desc
        self._attr_unique_id = local_unique_id(rt.dev_id, desc.key)
        self._attr_name = desc.name
        self._attr_device_info = device_info(rt)
        if desc.entity_category == "config":
            self._attr_entity_category = EntityCategory.CONFIG
        elif desc.entity_category == "diagnostic":
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        self._cloud_device: Any = None

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            async_dispatcher_connect(self.hass, signal_update(self.rt.dev_id), self._async_refresh)
        )
        await self._async_refresh_cloud()
        # make every local entity recognisable via the "Tuya Local" label
        reg = er.async_get(self.hass)
        local_label, _ = ensure_labels(self.hass, self.hub.store)
        reg_entry = reg.async_get(self.entity_id)
        if reg_entry is not None and local_label not in reg_entry.labels:
            reg.async_update_entity(self.entity_id, labels=set(reg_entry.labels) | {local_label})

    async def _async_refresh_cloud(self) -> None:
        self._cloud_device = await self.hub.cloud.async_cloud_device(self.rt.dev_id)

    @callback
    def _async_refresh(self, changed: frozenset[str] | None = None) -> None:
        if not self.rt.connected:
            self.hass.async_create_task(self._async_refresh_and_write(changed))
        else:
            self._handle_update(changed)
            self.async_write_ha_state()

    async def _async_refresh_and_write(self, changed: frozenset[str] | None = None) -> None:
        await self._async_refresh_cloud()
        self._handle_update(changed)
        self.async_write_ha_state()

    def _handle_update(self, changed: frozenset[str] | None) -> None:
        """Hook for event entities: consume the live DP changes of this update."""

    @property
    def connection(self) -> str:
        if self.rt.connected:
            return "local"
        if self._cloud_device is not None and getattr(self._cloud_device, "online", False):
            return "cloud_fallback"
        return "offline"

    @property
    def available(self) -> bool:
        return self.connection != "offline"

    def raw_for(self, code: str, dp_id: str | None = None) -> Any:
        """Current value for a cloud DP code (local value when connected, otherwise cloud)."""
        if self.rt.connected and dp_id is not None and dp_id in self.rt.dps:
            return self.rt.dps[dp_id]
        if self._cloud_device is not None:
            status = getattr(self._cloud_device, "status", None) or {}
            if code in status:
                return status[code]
        return self.rt.dps.get(dp_id) if dp_id is not None and not self.rt.connected else None

    def raw_value(self) -> Any:
        return self.raw_for(self.desc.code, self.desc.dp_id)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        worker = self.rt.worker
        return {
            "connection": self.connection,
            "local_ip": worker.ip if worker else None,
            "protocol_version": worker.version if worker else None,
            "tuya_device_id": self.rt.dev_id,
            "tuya_dp": self.desc.dp_id,
        }
