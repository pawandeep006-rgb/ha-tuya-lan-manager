"""Swap entity IDs between existing Tuya entities and our local ones.

Taking over: the old entity (from the core Tuya integration or from the older
tuya_local integration) is renamed to ``<entity_id>_cloud`` / ``<entity_id>_legacy``,
disabled and labelled "Tuya Cloud"; our local entity gets the original entity_id
(plus the user's name/icon/area/aliases) and the label "Tuya Local". Automations,
dashboards and history keep using the same entity_id.
Releasing does the reverse.
"""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er, label_registry as lr

from .const import DOMAIN, LOGGER
from .entity_map import EntityDesc
from .legacy import select_legacy_entity
from .store import LocalDataStore

LABEL_LOCAL = "Tuya Local"
LABEL_CLOUD = "Tuya Cloud"


def local_unique_id(dev_id: str, key: str) -> str:
    return f"{DOMAIN}.{dev_id}{key}"


def cloud_unique_id(dev_id: str, code: str) -> str:
    return f"tuya.{dev_id}{code}"


def ensure_labels(hass: HomeAssistant, store: LocalDataStore) -> tuple[str, str]:
    """IDs of the "Tuya Local" / "Tuya Cloud" labels; created when missing.

    A label that already exists with that name is reused but never recorded as
    ours, so removing the integration leaves it alone. Only labels this
    integration created itself are listed in ``store.meta["own_labels"]``.
    """
    reg = lr.async_get(hass)
    ids = []
    own = list(store.meta.get("own_labels") or [])
    for name, icon, color in (
        (LABEL_LOCAL, "mdi:lan-connect", "green"),
        (LABEL_CLOUD, "mdi:cloud-outline", "grey"),
    ):
        label = reg.async_get_label_by_name(name)
        if label is None:
            label = reg.async_create(name, icon=icon, color=color)
            own.append(label.label_id)
            store.update_meta(own_labels=own)
        ids.append(label.label_id)
    return ids[0], ids[1]


def async_init_own_labels(hass: HomeAssistant, entry: ConfigEntry, store: LocalDataStore) -> None:
    """Up to 0.5.x the created label IDs were not recorded: count a label as ours
    when it was created after this config entry."""
    if "own_labels" in store.meta:
        return
    reg = lr.async_get(hass)
    own = []
    for name in (LABEL_LOCAL, LABEL_CLOUD):
        label = reg.async_get_label_by_name(name)
        created = getattr(label, "created_at", None) if label else None
        if label is not None and created is not None and created >= entry.created_at:
            own.append(label.label_id)
    store.update_meta(own_labels=own)


def _free_entity_id(reg: er.EntityRegistry, wanted: str) -> str:
    candidate, i = wanted, 2
    while reg.async_get(candidate) is not None:
        candidate = f"{wanted}_{i}"
        i += 1
    return candidate


def _legacy_candidates(reg: er.EntityRegistry, dev_id: str) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    prefix = f"{dev_id}-"
    for entry in reg.entities.values():
        if getattr(entry, "platform", None) != "tuya_local":
            continue
        uid = entry.unique_id or ""
        if uid.startswith(prefix):
            suffix = uid[len(prefix) :]
        elif uid.startswith(dev_id):
            suffix = uid[len(dev_id) :].lstrip("-")
        else:
            continue
        out.append(
            {
                "entity_id": entry.entity_id,
                "unique_id": uid,
                "suffix": suffix,
                "platform": entry.platform,
                "original_name": entry.original_name,
                "name": entry.name,
                "icon": entry.icon,
                "area_id": entry.area_id,
                "aliases": set(entry.aliases),
                "labels": set(entry.labels),
                "device_id": entry.device_id,
            }
        )
    return out


def async_take_over(
    hass: HomeAssistant,
    entry: ConfigEntry,
    dev_id: str,
    descs: list[EntityDesc],
    mapping: dict[str, Any],
    store: LocalDataStore,
    device_registry_id: str | None = None,
) -> list[EntityDesc]:
    """Prepare registry entries. Returns the descriptions that should become entities.

    ``mapping`` (stored per device) is updated in place: {key: {...}}.
    Priority: existing entity of ours, then an old tuya_local entity, then the
    core Tuya cloud entity, otherwise a brand new entity.
    """
    reg = er.async_get(hass)
    local_label, cloud_label = ensure_labels(hass, store)
    legacy_candidates = _legacy_candidates(reg, dev_id)
    used_legacy: set[str] = set()
    result: list[EntityDesc] = []

    for desc in descs:
        uid = local_unique_id(dev_id, desc.key)
        ours = reg.async_get_entity_id(desc.platform, DOMAIN, uid)
        if ours:
            entry_ = reg.async_get(ours)
            if entry_ and local_label not in entry_.labels:
                reg.async_update_entity(ours, labels=set(entry_.labels) | {local_label})
            result.append(desc)
            continue

        legacy = select_legacy_entity(desc, legacy_candidates, used_legacy)
        if legacy is not None:
            used_legacy.add(legacy["entity_id"])
            original_id = legacy["entity_id"]
            renamed = _free_entity_id(reg, f"{original_id}_legacy")
            reg.async_update_entity(
                original_id,
                new_entity_id=renamed,
                disabled_by=er.RegistryEntryDisabler.USER,
            )
            _move_history(hass, renamed, original_id)
            created = reg.async_get_or_create(
                desc.platform,
                DOMAIN,
                uid,
                config_entry=entry,
                device_id=device_registry_id or legacy.get("device_id"),
                suggested_object_id=original_id.split(".", 1)[1],
                original_name=legacy.get("original_name") or desc.name,
            )
            updates: dict[str, Any] = {
                "labels": (set(legacy.get("labels") or set()) - {cloud_label}) | {local_label},
                "name": legacy.get("name"),
                "icon": legacy.get("icon"),
                "area_id": legacy.get("area_id"),
                "aliases": set(legacy.get("aliases") or set()),
            }
            if created.entity_id != original_id:
                updates["new_entity_id"] = original_id
            reg.async_update_entity(created.entity_id, **updates)
            mapping[desc.key] = {
                "entity_id": original_id,
                "legacy_entity_id": renamed,
                "cloud_entity_id": None,
                "original_name": legacy.get("original_name"),
                "source": "tuya_local",
            }
            desc.name = legacy.get("original_name") or desc.name
            LOGGER.info(
                "Took over %s from the previous tuya_local integration (legacy copy: %s)",
                original_id,
                renamed,
            )
            result.append(desc)
            continue

        cloud_id = reg.async_get_entity_id(desc.platform, "tuya", cloud_unique_id(dev_id, desc.code))
        cloud = reg.async_get(cloud_id) if cloud_id else None
        if cloud is not None and cloud.disabled_by is not None:
            # Respect a disabled cloud entity, but still create our local entity.
            mapping[desc.key] = {
                "entity_id": None,
                "legacy_entity_id": None,
                "cloud_entity_id": None,
                "original_name": None,
                "source": None,
            }
            result.append(desc)
            continue

        if cloud is not None:
            original_id = cloud.entity_id
            renamed = _free_entity_id(reg, f"{original_id}_cloud")
            reg.async_update_entity(
                original_id,
                new_entity_id=renamed,
                disabled_by=er.RegistryEntryDisabler.USER,
                labels=set(cloud.labels) | {cloud_label},
            )
            # the rename above moved X's history to X_cloud: move it straight back
            _move_history(hass, renamed, original_id)
            created = reg.async_get_or_create(
                desc.platform,
                DOMAIN,
                uid,
                config_entry=entry,
                device_id=device_registry_id or cloud.device_id,
                suggested_object_id=original_id.split(".", 1)[1],
                original_name=cloud.original_name or desc.name,
            )
            updates = {
                "labels": (set(cloud.labels) - {cloud_label}) | {local_label},
                "name": cloud.name,
                "icon": cloud.icon,
                "area_id": cloud.area_id,
                "aliases": set(cloud.aliases),
            }
            if created.entity_id != original_id:
                updates["new_entity_id"] = original_id
            reg.async_update_entity(created.entity_id, **updates)
            mapping[desc.key] = {
                "entity_id": original_id,
                "legacy_entity_id": None,
                "cloud_entity_id": renamed,
                "original_name": cloud.original_name,
                "source": "tuya",
            }
            desc.name = cloud.original_name or desc.name
            LOGGER.info("Took over %s from the cloud integration (cloud copy: %s)", original_id, renamed)
        else:
            # no cloud or legacy counterpart: create the entity normally
            mapping[desc.key] = {
                "entity_id": None,
                "legacy_entity_id": None,
                "cloud_entity_id": None,
                "original_name": None,
                "source": None,
            }
        result.append(desc)
    return result


def _move_history(hass: HomeAssistant, old_entity_id: str, new_entity_id: str) -> None:
    """Queue a recorder rename of history + long-term statistics (old -> new).

    Home Assistant moves history along with every entity_id rename. A takeover
    renames the old entity X -> X_cloud, which would carry X's history (and
    Energy dashboard statistics) away to X_cloud. Queuing the reverse move right
    after the rename (the recorder works through its queue in order) keeps the
    history on X, where automations, dashboards and the Energy dashboard look.
    """
    if "recorder" not in hass.config.components:
        return
    from homeassistant.components.recorder.statistics import (  # noqa: PLC0415
        async_update_statistics_metadata,
    )
    from homeassistant.helpers.recorder import get_instance  # noqa: PLC0415

    get_instance(hass).async_update_states_metadata(old_entity_id, new_entity_id=new_entity_id)
    async_update_statistics_metadata(hass, old_entity_id, new_statistic_id=new_entity_id)


def async_remove_labels(hass: HomeAssistant, store: LocalDataStore) -> None:
    """Delete the labels this integration created (integration removed); never a user's own label."""
    reg = lr.async_get(hass)
    for label_id in store.meta.get("own_labels") or []:
        if reg.async_get(label_id) is not None:
            reg.async_delete(label_id)


def async_release(hass: HomeAssistant, store: LocalDataStore, dev_id: str, mapping: dict[str, Any]) -> None:
    """Give every entity_id back to the old integration."""
    reg = er.async_get(hass)
    _, cloud_label = ensure_labels(hass, store)
    for key, info in list(mapping.items()):
        for platform in ("switch", "sensor", "binary_sensor", "light", "select", "fan", "event"):
            ours = reg.async_get_entity_id(platform, DOMAIN, local_unique_id(dev_id, key))
            if ours:
                reg.async_remove(ours)
        legacy_id = info.get("legacy_entity_id")
        cloud_id = info.get("cloud_entity_id")
        restore_id = legacy_id if legacy_id and reg.async_get(legacy_id) else cloud_id
        if restore_id and reg.async_get(restore_id):
            old = reg.async_get(restore_id)
            target = info["entity_id"]
            if reg.async_get(target) is not None:
                target = _free_entity_id(reg, target)
            # The rename below makes the recorder move the old entity's history
            # to the target. Park X's full history on the old copy first, so
            # that move carries it back instead of colliding.
            _move_history(hass, info["entity_id"], restore_id)
            updates: dict[str, Any] = {
                "new_entity_id": target,
                "disabled_by": None,
                "labels": set(old.labels) - {cloud_label},
            }
            reg.async_update_entity(restore_id, **updates)
            LOGGER.info("Gave %s back to the previous integration", target)
        mapping.pop(key, None)
    # connection sensor
    conn = reg.async_get_entity_id("binary_sensor", DOMAIN, local_unique_id(dev_id, "_connection"))
    if conn:
        reg.async_remove(conn)
