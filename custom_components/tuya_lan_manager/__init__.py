"""Tuya LAN Manager: inventory of Tuya devices with everything needed for local control."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady

from . import websocket_api
from .cloud_source import CloudAuthError, CloudSourceError
from .const import (
    CONF_SOURCE,
    CONF_TOKEN_INFO,
    DOMAIN,
    LOGGER,
    PANEL_COMPONENT,
    PANEL_STATIC_URL,
    PANEL_URL,
    SOURCE_QR,
)
from .hub import LocalManagerHub
from .store import LocalDataStore
from .takeover import async_init_own_labels, async_release, async_remove_labels

TuyaLocalConfigEntry = ConfigEntry  # runtime_data: LocalManagerHub

_VERSION = "0.8.0"
PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.EVENT,
    Platform.FAN,
    Platform.LIGHT,
    Platform.SENSOR,
    Platform.SWITCH,
]


async def async_setup_entry(hass: HomeAssistant, entry: TuyaLocalConfigEntry) -> bool:
    if entry.data.get(CONF_SOURCE) != SOURCE_QR or CONF_TOKEN_INFO not in entry.data:
        # Set up with 0.5.x via the core Tuya integration: that source is gone,
        # Home Assistant now asks for the Smart Life QR login (reauth).
        raise ConfigEntryAuthFailed("Log in with the Smart Life app to keep using Tuya LAN Manager")
    hub = LocalManagerHub(hass, entry)
    await hub.async_start()
    entry.runtime_data = hub
    try:
        await hub.async_setup_local()
    except CloudAuthError as err:
        # Tuya no longer accepts the saved login: ask for a new one instead of retrying
        await hub.async_stop()
        raise ConfigEntryAuthFailed(str(err)) from err
    except CloudSourceError as err:
        await hub.async_stop()
        raise ConfigEntryNotReady(str(err)) from err

    domain_data = hass.data.setdefault(DOMAIN, {})
    if not domain_data.get("static_registered"):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(PANEL_STATIC_URL, str(Path(__file__).parent / "frontend"), False)]
        )
        websocket_api.async_register(hass)
        domain_data["static_registered"] = True

    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_URL,
        webcomponent_name=PANEL_COMPONENT,
        sidebar_title="Tuya LAN Manager",
        sidebar_icon="mdi:lan-connect",
        module_url=f"{PANEL_STATIC_URL}/tuya-lan-manager-panel.js?v={_VERSION}",
        require_admin=True,
    )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_remove_entry(hass: HomeAssistant, entry: TuyaLocalConfigEntry) -> None:
    """Integration deleted: give everything back to the Tuya cloud integration.

    Every taken-over entity ID goes back to its cloud entity (re-enabled, name,
    area and labels kept), our labels and stored data are deleted, and the Tuya
    integration is reloaded so its entities come back to life. Afterwards Home
    Assistant works exactly as before this integration was installed.
    """
    store = LocalDataStore(hass)
    await store.async_load()
    async_init_own_labels(hass, entry, store)
    released = 0
    for dev_id, data in store.devices.items():
        mapping = data.get("takeover") or {}
        if mapping:
            async_release(hass, store, dev_id, mapping)
            released += 1
    async_remove_labels(hass, store)
    await store.async_remove()
    for tuya_entry in hass.config_entries.async_entries("tuya"):
        if tuya_entry.state is ConfigEntryState.LOADED:
            hass.config_entries.async_schedule_reload(tuya_entry.entry_id)
    LOGGER.info("Tuya LAN Manager removed: %s devices given back to the Tuya cloud integration", released)


async def async_unload_entry(hass: HomeAssistant, entry: TuyaLocalConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    frontend.async_remove_panel(hass, PANEL_URL)
    await entry.runtime_data.async_stop()
    return unloaded
