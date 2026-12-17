"""Runtime object tying cloud source, discovery and the local store together."""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.dispatcher import async_dispatcher_send, dispatcher_send
from homeassistant.helpers.event import async_track_time_interval

from .cloud_source import CloudAuthError, CloudSource, CloudSourceError
from .const import CLOUD_PUSH_CATEGORIES, DOMAIN, LOGGER, SLEEPY_CATEGORIES
from .discovery import TuyaDiscovery
from .entity_map import EntityDesc, build_descriptions
from .local_device import LocalDevice
from .probe import probe_device
from .store import LocalDataStore
from .takeover import async_init_own_labels, async_release, async_take_over


def signal_update(dev_id: str) -> str:
    return f"{DOMAIN}_update_{dev_id}"


@dataclass
class DeviceRuntime:
    """A device under local control."""

    device: dict[str, Any]
    descs: list[EntityDesc]
    worker: LocalDevice | None = None
    dps: dict[str, Any] = field(default_factory=dict)

    @property
    def dev_id(self) -> str:
        return self.device["id"]

    @property
    def connected(self) -> bool:
        return bool(self.worker and self.worker.connected)


class LocalManagerHub:
    """Everything the panel needs."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.cloud = CloudSource(hass, entry)
        self.store = LocalDataStore(hass)
        self.discovery = TuyaDiscovery(hass, self._on_discovered)
        self.deep_scan_running = False
        self.deep_scan_progress: dict[str, Any] = {}
        self.runtimes: dict[str, DeviceRuntime] = {}
        self._unsub_fallback = None
        self._unsub_cloud_poll = None
        self._unsub_nudge = None
        self.cloud.on_cloud_update = self._on_cloud_update

    async def async_start(self) -> None:
        await self.store.async_load()
        async_init_own_labels(self.hass, self.entry, self.store)
        await self.discovery.async_start()

    async def async_stop(self) -> None:
        for unsub in (self._unsub_fallback, self._unsub_cloud_poll, self._unsub_nudge):
            if unsub:
                unsub()
        for rt in self.runtimes.values():
            if rt.worker:
                rt.worker.stop()
        self.discovery.async_stop()
        await self.store.async_save()
        await self.cloud.async_close()

    # ------------------------------------------------------------------ local control
    def local_control_ids(self) -> list[str]:
        return [dev_id for dev_id, data in self.store.devices.items() if data.get("local_control")]

    async def async_setup_local(self) -> None:
        """Build runtimes for all devices with local control on (called before platforms)."""
        wanted = self.local_control_ids()
        if not wanted:
            return
        devices = {d["id"]: d for d in await self.cloud.async_get_devices()}
        dev_reg = dr.async_get(self.hass)
        for dev_id in wanted:
            device = devices.get(dev_id)
            if device is None:
                LOGGER.warning("Device %s has local control on but is no longer in the Tuya account", dev_id)
                continue
            stored = self.store.get(dev_id)
            mapping = stored.setdefault("takeover", {})
            local_device = self._async_mirror_device(dev_reg, device)
            descs = async_take_over(
                self.hass,
                self.entry,
                dev_id,
                build_descriptions(device),
                mapping,
                self.store,
                local_device.id,
            )
            main_switches = [
                d for d in descs if d.platform == "switch" and d.entity_category is None
            ]
            for desc in descs:
                if desc.platform in ("light", "fan") or (
                    len(main_switches) == 1 and desc is main_switches[0]
                ):
                    # main feature: the entity is named after the device ("Terras verlichting",
                    # not "Switch"), so HA 2026.11+ shows a useful name everywhere
                    desc.name = None
                    continue
                desc.name = (mapping.get(desc.key) or {}).get("original_name") or desc.name
                if desc.extra.get("number") and desc.name and not desc.name.endswith(desc.extra["number"]):
                    desc.name = f"{desc.name} {desc.extra['number']}"
            self.store.update(dev_id, takeover=mapping)
            rt = DeviceRuntime(device=device, descs=descs)
            if not self._start_worker(rt):
                LOGGER.warning("No LAN IP/version known for %s; it stays on the cloud until a scan finds it", device["name"])
            self.runtimes[dev_id] = rt
        self._unsub_fallback = async_track_time_interval(self.hass, self._refresh_fallback, timedelta(seconds=15))
        self._unsub_cloud_poll = async_track_time_interval(
            self.hass, self._async_poll_cloud, timedelta(minutes=5)
        )
        self._unsub_nudge = async_track_time_interval(
            self.hass, self._async_nudge_discovery, timedelta(seconds=60)
        )

    def _start_worker(self, rt: DeviceRuntime) -> bool:
        """(Re)start the local connection worker for a runtime, if IP/key/version are known."""
        stored = self.store.get(rt.dev_id)
        ip = stored.get("manual_ip") or stored.get("ip")
        version = (stored.get("probe") or {}).get("version") or stored.get("version")
        if not (ip and version and rt.device.get("local_key")):
            return False
        if rt.worker:
            rt.worker.stop()
        rt.worker = LocalDevice(
            rt.dev_id,
            ip,
            rt.device["local_key"],
            version,
            self._worker_dps,
            self._worker_state,
        )
        rt.worker.start()
        return True

    async def _async_nudge_discovery(self, _now: Any = None) -> None:
        """Ask v3.5 devices to announce themselves again while one is not connected locally."""
        if not any(rt.worker is None or not rt.connected for rt in self.runtimes.values()):
            return
        await self.hass.async_add_executor_job(self.discovery.send_app_broadcast)

    def _our_devices(self, dev_reg: dr.DeviceRegistry, dev_id: str) -> list[dr.DeviceEntry]:
        """Device entries of this config entry for a Tuya device (current and pre-0.6 identifier)."""
        idents = {(DOMAIN, dev_id), ("tuya", dev_id)}
        return [
            d
            for d in dr.async_entries_for_config_entry(dev_reg, self.entry.entry_id)
            if d.identifiers & idents
        ]

    def _async_mirror_device(self, dev_reg: dr.DeviceRegistry, device: dict[str, Any]) -> dr.DeviceEntry:
        """Our own device entry, identified as (tuya_lan_manager, <device id>).

        Name and area are copied from the Tuya integration's device only once,
        when our device is created; after that they are the user's to change.
        """
        dev_id = device["id"]
        ident = (DOMAIN, dev_id)
        for existing in self._our_devices(dev_reg, dev_id):
            if ident not in existing.identifiers:
                # created by 0.5.x with the core integration's ("tuya", id): migrate, keep name and area
                existing = dev_reg.async_update_device(existing.id, new_identifiers={ident}) or existing
            return existing

        ours = dev_reg.async_get_or_create(
            config_entry_id=self.entry.entry_id,
            identifiers={ident},
            name=device["name"],
            manufacturer="Tuya",
            model=device.get("product_name"),
        )
        cloud = next(
            (d for d in dev_reg.async_get_devices(identifiers={("tuya", dev_id)}) if d.id != ours.id),
            None,
        )
        legacy = next(
            (d for d in dev_reg.async_get_devices(identifiers={("tuya_local", dev_id)}) if d.id != ours.id),
            None,
        )
        name_by_user = (
            (cloud.name_by_user if cloud and cloud.name_by_user else None)
            or (legacy.name_by_user if legacy and legacy.name_by_user else None)
        )
        area_id = (
            (cloud.area_id if cloud and cloud.area_id else None)
            or (legacy.area_id if legacy and legacy.area_id else None)
        )
        if name_by_user or area_id:
            ours = (
                dev_reg.async_update_device(ours.id, name_by_user=name_by_user, area_id=area_id)
                or ours
            )
        return ours

    def _async_remove_device(self, dev_id: str) -> None:
        dev_reg = dr.async_get(self.hass)
        for d in self._our_devices(dev_reg, dev_id):
            dev_reg.async_remove_device(d.id)

    def _on_cloud_update(self, dev_id: str, changed: set[str] | None = None) -> None:
        """Cloud push for a device (MQ thread): refresh it when it runs on the cloud fallback."""
        rt = self.runtimes.get(dev_id)
        if rt is not None and not rt.connected:
            codes = frozenset(changed) if changed else None
            self.hass.loop.call_soon_threadsafe(self._async_dispatch_update, dev_id, codes)

    @callback
    def _async_dispatch_update(self, dev_id: str, changed: frozenset[str] | None = None) -> None:
        """Push a cloud state change to the device's entities from the event loop."""
        async_dispatcher_send(self.hass, signal_update(dev_id), changed)

    async def _async_poll_cloud(self, _now: Any = None) -> None:
        """Safety net next to the push channel: reload the cloud state while a device is on fallback."""
        if not any(not rt.connected for rt in self.runtimes.values()):
            return
        try:
            await self.cloud.async_refresh()
        except CloudAuthError as err:
            LOGGER.warning("Tuya login no longer accepted, asking for a new login: %s", err)
            self.entry.async_start_reauth(self.hass)
            return
        except CloudSourceError as err:
            LOGGER.debug("Cloud refresh failed: %s", err)
            return
        self._refresh_fallback()

    @staticmethod
    def _dp_codes(rt: DeviceRuntime, dp_ids: set[str]) -> set[str]:
        """Translate local DP ids to the cloud DP codes used by entity descriptors."""
        codes: set[str] = set()
        mapping = rt.device.get("dps") or {}
        for dp in dp_ids:
            code = (mapping.get(str(dp)) or {}).get("code")
            if code:
                codes.add(code)
        for desc in rt.descs:
            if desc.dp_id and desc.dp_id in dp_ids and desc.code:
                codes.add(desc.code)
            for source in desc.extra.get("sources") or []:
                if str(source.get("dp_id")) in dp_ids:
                    codes.add(source["code"])
        return codes

    def _worker_dps(self, dev_id: str, dps: dict[str, Any], full: bool = False) -> None:
        """Called from a worker thread."""
        rt = self.runtimes.get(dev_id)
        if rt is None:
            return
        incoming = {str(k): v for k, v in dps.items()}
        old = dict(rt.dps)
        rt.dps.update(incoming)
        if full:
            # Reconnect/full poll: only report values that actually changed, so
            # sticky event flags (e.g. doorbell=true) do not re-trigger.
            changed_dp = {dp for dp, value in incoming.items() if dp in old and old[dp] != value}
        else:
            changed_dp = set(incoming)
        codes = self._dp_codes(rt, changed_dp)
        dispatcher_send(self.hass, signal_update(dev_id), frozenset(codes) if codes else None)

    def _worker_state(self, dev_id: str, connected: bool, error: str | None) -> None:
        """Called from a worker thread."""
        if connected:
            LOGGER.info("Local connection to %s established", dev_id)
        dispatcher_send(self.hass, signal_update(dev_id))

    @callback
    def _refresh_fallback(self, _now: Any = None) -> None:
        """While a device is on cloud fallback, push the cloud state to its entities."""
        for dev_id, rt in self.runtimes.items():
            if not rt.connected:
                async_dispatcher_send(self.hass, signal_update(dev_id))

    async def async_send(self, rt: DeviceRuntime, desc: EntityDesc, value: Any) -> str:
        """Send a value; locally when possible, otherwise via the cloud. Returns the path used."""
        if rt.worker and desc.dp_id and rt.worker.send({desc.dp_id: value}):
            rt.dps[desc.dp_id] = value  # optimistic; the device confirms with a push
            async_dispatcher_send(self.hass, signal_update(rt.dev_id))
            return "local"
        await self.cloud.async_send_commands(rt.dev_id, [{"code": desc.code, "value": value}])
        return "cloud"

    async def async_send_many(self, rt: DeviceRuntime, items: list[tuple[str, str | None, Any, Any]]) -> str:
        """Send several DPs at once: items are (cloud_code, dp_id, local_value, cloud_value)."""
        local = {dp: lv for _, dp, lv, _ in items if dp is not None}
        if rt.worker and len(local) == len(items) and rt.worker.send(local):
            rt.dps.update(local)
            async_dispatcher_send(self.hass, signal_update(rt.dev_id))
            return "local"
        await self.cloud.async_send_commands(rt.dev_id, [{"code": c, "value": cv} for c, _, _, cv in items])
        return "cloud"

    async def async_set_local_control(self, dev_id: str, enabled: bool) -> None:
        stored = self.store.get(dev_id)
        if enabled:
            self.store.update(dev_id, local_control=True)
        else:
            mapping = stored.get("takeover") or {}
            async_release(self.hass, self.store, dev_id, mapping)
            self._async_remove_device(dev_id)
            self.store.update(dev_id, local_control=False, takeover={})
        await self.store.async_save()
        self.hass.config_entries.async_schedule_reload(self.entry.entry_id)

    @callback
    async def async_enable_local_many(self, dev_ids: list[str]) -> int:
        """Put several devices under local control with a single reload."""
        for dev_id in dev_ids:
            self.store.update(dev_id, local_control=True)
        if dev_ids:
            await self.store.async_save()
            self.hass.config_entries.async_schedule_reload(self.entry.entry_id)
        return len(dev_ids)

    def _on_discovered(self, dev_id: str, record: dict[str, Any]) -> None:
        stored = self.store.get(dev_id)
        new_ip = record.get("ip")
        new_version = record.get("version")
        if stored.get("ip") != new_ip or (new_version and stored.get("version") != new_version):
            self.store.update(dev_id, ip=new_ip, **({"version": new_version} if new_version else {}))
        stored["last_seen"] = record["last_seen"]
        if stored.get("manual_ip"):
            return
        rt = self.runtimes.get(dev_id)
        if rt is None:
            return
        current_ip = rt.worker.ip if rt.worker else None
        current_version = str(rt.worker.version) if rt.worker else None
        ip_changed = bool(new_ip and new_ip != current_ip)
        version_changed = bool(new_version and str(new_version) != current_version)
        if rt.worker is None or ip_changed or version_changed:
            if rt.worker is not None:
                LOGGER.info(
                    "LAN address for %s changed (%s -> %s); reconnecting",
                    rt.device.get("name") or dev_id,
                    current_ip,
                    new_ip or stored.get("manual_ip") or stored.get("ip"),
                )
            if self._start_worker(rt):
                async_dispatcher_send(self.hass, signal_update(dev_id))

    def _effective_ip(self, dev_id: str) -> str | None:
        stored = self.store.get(dev_id)
        return stored.get("manual_ip") or stored.get("ip")

    async def async_devices(self, refresh: bool = False) -> list[dict[str, Any]]:
        devices = await self.cloud.async_get_devices(refresh=refresh)
        now = time.time()
        out = []
        for dev in devices:
            local = dict(self.store.get(dev["id"]))
            seen = self.discovery.found.get(dev["id"])
            last_seen = seen["last_seen"] if seen else local.get("last_seen")
            probe = local.get("probe") or {}
            if probe.get("ok"):
                state = "ok"
            elif probe:
                state = "error"
            elif self._effective_ip(dev["id"]):
                state = "found"
            elif dev["sub"]:
                state = "sub"
            elif dev["category"] in SLEEPY_CATEGORIES:
                state = "sleepy"
            else:
                state = "unknown"
            out.append(
                {
                    **dev,
                    "local": {
                        "ip": self._effective_ip(dev["id"]),
                        "discovered_ip": local.get("ip"),
                        "manual_ip": local.get("manual_ip"),
                        "version": probe.get("version") if probe.get("ok") else local.get("version"),
                        "last_seen_ago": int(now - last_seen) if last_seen else None,
                        "probe": probe,
                        "state": state,
                        "sleepy": dev["category"] in SLEEPY_CATEGORIES,
                        "local_control": bool(local.get("local_control")),
                        "supported": [d.key for d in build_descriptions(dev)],
                        "cloud_push": (
                            dev["category"] in CLOUD_PUSH_CATEGORIES
                            and bool(build_descriptions(dev))
                        ),
                        "connected": self.runtimes[dev["id"]].connected if dev["id"] in self.runtimes else None,
                        "connection_error": (
                            self.runtimes[dev["id"]].worker.last_error
                            if dev["id"] in self.runtimes and self.runtimes[dev["id"]].worker
                            else None
                        ),
                        "entities": [m.get("entity_id") for m in (local.get("takeover") or {}).values()],
                        "switch_on": self._switch_state(dev["id"]),
                    },
                }
            )
        return out

    async def async_probe(self, dev_id: str) -> dict[str, Any]:
        devices = {d["id"]: d for d in await self.cloud.async_get_devices()}
        dev = devices.get(dev_id)
        if dev is None:
            return {"ok": False, "error": "Unknown device"}
        ip = self._effective_ip(dev_id)
        if not ip:
            return {"ok": False, "error": "No LAN IP known yet: run a scan or enter the IP manually"}
        if not dev["local_key"]:
            return {"ok": False, "error": "No local_key available from the cloud"}
        rt = self.runtimes.get(dev_id)
        if rt is not None and rt.worker is not None:
            # under local control: the device accepts one connection, which the worker holds
            return {
                "ok": rt.connected,
                "version": rt.worker.version,
                "dps": rt.dps,
                "ms": 0,
                "ip": rt.worker.ip,
                "error": None if rt.connected else rt.worker.last_error,
                "at": time.time(),
            }
        stored = self.store.get(dev_id)
        result = await self.hass.async_add_executor_job(
            probe_device, dev_id, ip, dev["local_key"], stored.get("version")
        )
        self.store.update(dev_id, probe=result)
        return result

    def _main_switch(self, rt: DeviceRuntime) -> tuple[str, str] | None:
        """(name, dp) of the DP that switches the device itself (first socket / the light)."""
        for desc in rt.descs:
            if desc.platform == "light" and desc.extra.get("switch"):
                return desc.extra["switch"][0], desc.extra["switch"][1]
        for desc in rt.descs:
            if desc.platform == "fan" and desc.extra.get("switch"):
                return desc.extra["switch"][0], desc.extra["switch"][1]
        for desc in rt.descs:
            if desc.platform == "switch" and desc.entity_category is None and desc.dp_id:
                return desc.code, desc.dp_id
        return None

    def _switch_state(self, dev_id: str) -> bool | None:
        rt = self.runtimes.get(dev_id)
        target = self._main_switch(rt) if rt else None
        value = rt.dps.get(target[1]) if target else None
        return value if isinstance(value, bool) else None

    async def _await_dp(self, rt: DeviceRuntime, dp: str, value: Any, timeout: float) -> int | None:
        """Wait until the device itself reports dp == value. Returns ms, or None on timeout."""
        started = time.monotonic()
        while time.monotonic() - started < timeout:
            if rt.dps.get(dp) == value:
                return int((time.monotonic() - started) * 1000)
            await asyncio.sleep(0.05)
        return None

    async def async_switch_test(self, dev_id: str, hold: float = 2.0) -> dict[str, Any]:
        """Toggle the main switch over the LAN only (never the cloud), then put it back.

        Success means the device itself confirmed both changes on the local connection.
        """
        rt = self.runtimes.get(dev_id)
        if rt is None or rt.worker is None:
            return {"ok": False, "error": "not_local"}
        if not rt.connected:
            return {"ok": False, "error": "not_connected", "detail": rt.worker.last_error}
        target = self._main_switch(rt)
        if target is None:
            return {"ok": False, "error": "no_switch"}
        code, dp = target
        original = rt.dps.get(dp)
        if not isinstance(original, bool):
            return {"ok": False, "error": "no_state"}
        steps = []
        for value in (not original, original):
            if not rt.worker.send({dp: value}):  # local queue only: no cloud fallback here
                return {"ok": False, "error": "not_connected", "code": code, "steps": steps}
            ms = await self._await_dp(rt, dp, value, 5)
            steps.append({"value": value, "ms": ms})
            if ms is None:
                if value == original:
                    break
                # first change not confirmed: still try to restore, then report
                rt.worker.send({dp: original})
                return {"ok": False, "error": "no_confirm", "code": code, "steps": steps}
            if value != original:
                await asyncio.sleep(hold)
        ok = all(s["ms"] is not None for s in steps)
        async_dispatcher_send(self.hass, signal_update(dev_id))
        return {"ok": ok, "error": None if ok else "no_confirm", "code": code, "dp": dp, "steps": steps}

    def set_manual_ip(self, dev_id: str, ip: str | None) -> None:
        self.store.update(dev_id, manual_ip=ip or None, probe=None)

    async def async_export(self) -> list[dict[str, Any]]:
        """Export in tinytuya devices.json style (usable for tuya-local / localtuya)."""
        export = []
        for dev in await self.async_devices():
            export.append(
                {
                    "name": dev["name"],
                    "id": dev["id"],
                    "key": dev["local_key"],
                    "ip": dev["local"]["ip"] or "",
                    "version": dev["local"]["version"] or "",
                    "category": dev["category"],
                    "product_id": dev["product_id"],
                    "product_name": dev["product_name"],
                    "sub": dev["sub"],
                    "node_id": dev["node_id"],
                    "mapping": dev["dps"],
                }
            )
        return export
