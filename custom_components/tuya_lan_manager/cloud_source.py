"""Tuya cloud devices (incl. local_key) via our own Smart Life QR login."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from tuya_sharing import CustomerDevice, Manager, SharingDeviceListener, SharingTokenListener

from .const import (
    CONF_ENDPOINT,
    CONF_TERMINAL_ID,
    CONF_TOKEN_INFO,
    CONF_USER_CODE,
    LOGGER,
    TUYA_CLIENT_ID,
)


class CloudSourceError(Exception):
    """Raised when no device list can be obtained (network or server problem; retried)."""


class CloudAuthError(CloudSourceError):
    """Tuya rejected the saved login: the user has to log in again."""


def _cloud_error(err: Exception) -> CloudSourceError:
    """The SDK raises generic errors; "sign invalid" means the saved login is no longer accepted."""
    if "sign invalid" in str(err):
        return CloudAuthError(f"Tuya rejected the login: {err}")
    return CloudSourceError(f"Tuya cloud request failed: {err}")


def _mark_set_up(manager: Manager) -> None:
    """The SDK only subscribes to the push channel for devices with set_up=True (default False).

    The device objects are new after every update_device_cache(), so this runs each time.
    """
    for device in manager.device_map.values():
        device.set_up = True


def _plain(value: Any) -> Any:
    """Convert SDK objects (SimpleNamespace / dataclass-like) to JSON-able data."""
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if hasattr(value, "__dict__"):
        return {k: _plain(v) for k, v in vars(value).items() if not k.startswith("_")}
    return str(value)


def device_to_dict(device: Any) -> dict[str, Any]:
    """Extract the fields we need from a tuya_sharing CustomerDevice."""
    g = lambda name, default=None: getattr(device, name, default)  # noqa: E731

    # local_strategy: {dp_id: {"status_code": code, "config_item": {...}}}
    dps: dict[str, dict[str, Any]] = {}
    for dp_id, strat in (g("local_strategy") or {}).items():
        strat = strat or {}
        item = strat.get("config_item") or {}
        dps[str(dp_id)] = {
            "code": strat.get("status_code"),
            "type": item.get("valueType"),
            "values": item.get("valueDesc"),
        }

    functions = {}
    for code, func in (g("function") or {}).items():
        functions[code] = {"type": getattr(func, "type", None), "values": getattr(func, "values", None)}
    status_range = {}
    for code, rng in (g("status_range") or {}).items():
        status_range[code] = {"type": getattr(rng, "type", None), "values": getattr(rng, "values", None)}

    return {
        "id": g("id"),
        "name": g("name"),
        "local_key": g("local_key") or "",
        "category": g("category"),
        "product_id": g("product_id"),
        "product_name": g("product_name"),
        "online": bool(g("online")),
        "cloud_ip": g("ip"),
        "sub": bool(g("sub")),
        "node_id": g("node_id"),
        "uuid": g("uuid"),
        "support_local": bool(g("support_local")),
        "status": _plain(g("status") or {}),
        "dps": dps,
        "functions": _plain(functions),
        "status_range": _plain(status_range),
    }


class _DeviceListener(SharingDeviceListener):
    """Forwards cloud push messages (MQ thread) to the hub."""

    def __init__(self, on_update: Callable[[str, set[str] | None], None]) -> None:
        self._on_update = on_update

    def update_device(
        self,
        device: CustomerDevice,
        updated_status_properties: list[str] | None = None,
        dp_timestamps: dict | None = None,
    ) -> None:
        changed = set(updated_status_properties) if updated_status_properties else None
        self._on_update(device.id, changed)

    def add_device(self, device: CustomerDevice) -> None:
        self._on_update(device.id, None)

    def remove_device(self, device_id: str) -> None:
        self._on_update(device_id, None)


class CloudSource:
    """Device list, local keys and the live cloud state, from our own Smart Life login.

    The login is independent of Home Assistant's Tuya integration: nothing of that
    integration's internals is used.
    """

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self._manager: Manager | None = None
        self.on_cloud_update: Callable[[str, set[str] | None], None] | None = None  # called from the MQ thread

    def _build_manager(self) -> Manager:
        """Log in, load the devices and start the push channel (runs in the executor)."""
        hass = self.hass
        entry = self.entry

        class _TokenListener(SharingTokenListener):
            def update_token(self, token_info: dict[str, Any]) -> None:
                data = {
                    **entry.data,
                    CONF_TOKEN_INFO: {
                        "t": token_info["t"],
                        "uid": token_info["uid"],
                        "expire_time": token_info["expire_time"],
                        "access_token": token_info["access_token"],
                        "refresh_token": token_info["refresh_token"],
                    },
                }
                hass.loop.call_soon_threadsafe(
                    lambda: hass.config_entries.async_update_entry(entry, data=data)
                )

        manager = Manager(
            TUYA_CLIENT_ID,
            entry.data[CONF_USER_CODE],
            entry.data[CONF_TERMINAL_ID],
            entry.data[CONF_ENDPOINT],
            entry.data[CONF_TOKEN_INFO],
            _TokenListener(),
        )
        manager.update_device_cache()
        _mark_set_up(manager)
        # Push channel: keeps device_map (status, online) current, which the
        # entities use while the LAN link of a device is down.
        manager.add_device_listener(_DeviceListener(self._on_cloud_update))
        manager.refresh_mq()
        return manager

    def _on_cloud_update(self, dev_id: str, changed: set[str] | None = None) -> None:
        if self.on_cloud_update is not None:
            self.on_cloud_update(dev_id, changed)

    async def async_get_manager(self) -> Manager:
        if self._manager is None:
            try:
                self._manager = await self.hass.async_add_executor_job(self._build_manager)
            except Exception as err:  # noqa: BLE001 - SDK raises generic errors
                raise _cloud_error(err) from err
        return self._manager

    async def async_refresh(self) -> None:
        """Reload the device list and states from the cloud, then resubscribe the push channel."""
        manager = await self.async_get_manager()

        def _refresh() -> None:
            manager.update_device_cache()
            _mark_set_up(manager)
            manager.refresh_mq()

        try:
            await self.hass.async_add_executor_job(_refresh)
        except Exception as err:  # noqa: BLE001 - SDK raises generic errors
            raise _cloud_error(err) from err

    async def async_send_commands(self, dev_id: str, commands: list[dict[str, Any]]) -> None:
        """Cloud fallback for commands."""
        manager = await self.async_get_manager()
        await self.hass.async_add_executor_job(manager.send_commands, dev_id, commands)

    async def async_cloud_device(self, dev_id: str) -> Any:
        try:
            manager = await self.async_get_manager()
        except CloudSourceError:
            return None
        return manager.device_map.get(dev_id)

    async def async_get_devices(self, refresh: bool = False) -> list[dict[str, Any]]:
        """Return all cloud devices as plain dicts."""
        if refresh:
            await self.async_refresh()
        manager = await self.async_get_manager()
        devices = []
        for device in list(manager.device_map.values()):
            try:
                devices.append(device_to_dict(device))
            except Exception:  # noqa: BLE001
                LOGGER.exception("Could not read Tuya device %s", getattr(device, "id", "?"))
        devices.sort(key=lambda d: (d["name"] or "").lower())
        return devices

    async def async_close(self) -> None:
        manager, self._manager = self._manager, None
        if manager is not None and manager.mq is not None:
            await self.hass.async_add_executor_job(manager.mq.stop)
