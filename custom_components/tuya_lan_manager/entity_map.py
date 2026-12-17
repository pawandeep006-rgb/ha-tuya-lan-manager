"""Which local entities a device gets, and how its DPs map to them.

Each description links a *cloud* DP code (what the core tuya integration uses in
its unique_id ``tuya.<device_id><code>`` or the empty suffix for fans) to a *local*
DP id (from the cloud's local_strategy mapping), so we can take over the matching
existing entity.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

# Some devices use a different code locally than in the cloud status
CODE_ALIASES = {
    "switch": ("switch_1",),
    "switch_1": ("switch",),
}

LIGHT_CATEGORIES = {"dj", "dd", "fwd", "dc", "xdd", "fsd", "tgq", "tgkg", "tyndj", "gyd"}
OUTLET_CATEGORIES = {"cz", "pc"}
# Smart locks: their status/event DPs are exposed as events, sensors and a
# binary sensor. They have no controllable switch/light/fan DP.
LOCK_CATEGORIES = {"ms"}
# Door lock unlock counters -> event type reported by the unlock event entity.
UNLOCK_EVENT_CODES = {
    "unlock_fingerprint": "fingerprint",
    "unlock_password": "password",
    "unlock_temporary": "temporary_password",
    "unlock_dynamic": "dynamic_password",
    "unlock_card": "card",
    "unlock_key": "key",
    "unlock_app": "app",
}
ALARM_LOCK_DEFAULT_OPTIONS = [
    "wrong_finger",
    "wrong_password",
    "wrong_card",
    "wrong_face",
    "tongue_bad",
    "too_hot",
    "unclosed_time",
    "tongue_not_out",
    "pry",
    "key_in",
    "low_battery",
    "power_off",
    "shock",
]
BATTERY_STATE_DEFAULT_OPTIONS = ["high", "medium", "low", "poweroff"]
# Same categories the core Tuya fan platform handles (fs = fan regulator).
FAN_CATEGORIES = {"cs", "fs", "fsd", "fskg", "kj", "ks", "ntq"}
FAN_SWITCH_CODES = ("switch_fan", "fan_switch", "switch")
FAN_SPEED_CODES = ("fan_speed_percent", "fan_speed", "speed", "fan_speed_enum")
# Some products do not expose every local DP in the Tuya cloud model. The
# HomeMate Fan Regulator (ewdmma4uccqydpmj) only reports DP 1 in the cloud but
# locally has DP 3 speed 1..5 and DP 14 child lock.
FAN_PROFILES: dict[str, dict[str, tuple]] = {
    "ewdmma4uccqydpmj": {
        "switch": ("switch", "1"),
        "speed": ("speed", "3", 1, 5),
        "child_lock": ("child_lock", "14"),
    },
}

SWITCH_CODES = (
    "switch",
    *(f"switch_{i}" for i in range(1, 9)),
    *(f"switch_usb{i}" for i in range(1, 7)),
    "child_lock",
)

# code -> (name, device_class, unit, state_class)
SENSOR_CODES: dict[str, tuple[str, str, str, str]] = {
    "cur_power": ("Power", "power", "W", "measurement"),
    "cur_current": ("Current", "current", "A", "measurement"),
    "cur_voltage": ("Voltage", "voltage", "V", "measurement"),
    "add_ele": ("Total energy", "energy", "kWh", "total_increasing"),
}


@dataclass
class EntityDesc:
    platform: str  # switch / fan / light / sensor
    code: str  # cloud code (used for the cloud unique_id; "" for fan)
    dp_id: str | None  # local DP id
    name: str | None
    device_class: str | None = None
    unit: str | None = None
    state_class: str | None = None
    entity_category: str | None = None
    scale: int = 0
    extra: dict[str, Any] = field(default_factory=dict)
    key_override: str | None = None

    @property
    def key(self) -> str:
        """Stable key for our own unique_id and the per-device takeover mapping."""
        return self.key_override or self.code or self.platform


def _values(raw: Any) -> dict[str, Any]:
    if isinstance(raw, dict):
        return raw
    try:
        return json.loads(raw or "{}")
    except (TypeError, ValueError):
        return {}


def find_dp(device: dict[str, Any], code: str) -> str | None:
    """Local DP id for a cloud code."""
    by_code = {v.get("code"): dp for dp, v in device.get("dps", {}).items()}
    if code in by_code:
        return by_code[code]
    for alias in CODE_ALIASES.get(code, ()):
        if alias in by_code:
            return by_code[alias]
    return None


def _first_dp(device: dict[str, Any], codes: tuple[str, ...]) -> tuple[str, str] | None:
    for code in codes:
        dp = find_dp(device, code)
        if dp is not None:
            return code, dp
    return None


def _range(device: dict[str, Any], code: str) -> dict[str, Any]:
    src = device.get("functions", {}).get(code) or device.get("status_range", {}).get(code) or {}
    return _values(src.get("values"))


def _enum_options(device: dict[str, Any], code: str, default: list[str]) -> list[str]:
    """Enum choices from the Tuya cloud model, falling back to the known DP values."""
    values = _range(device, code)
    options = values.get("range") if isinstance(values, dict) else None
    if isinstance(options, list) and options:
        return [str(option) for option in options]
    return list(default)


def fan_speed_percentage(value: Any, low: int, high: int) -> int | None:
    """Convert a raw device speed (e.g. 1..5) to a Home Assistant percentage."""
    if value is None or isinstance(value, bool):
        return None
    try:
        raw = float(value)
    except (TypeError, ValueError):
        return None
    count = max(1, high - low + 1)
    index = max(1, min(count, int(round(raw - low)) + 1))
    return int(round(index * 100 / count))


def fan_percentage_to_speed(percentage: float, low: int, high: int) -> int:
    """Convert a Home Assistant percentage back to a raw device speed."""
    count = max(1, high - low + 1)
    index = max(1, min(count, int(float(percentage) * count / 100 + 0.5)))
    return int(low + index - 1)


def _light_desc(device: dict[str, Any]) -> EntityDesc | None:
    status = device.get("status", {})
    functions = device.get("functions", {})
    has = lambda code: code in status or code in functions  # noqa: E731
    if not has("switch_led"):
        return None
    dp_switch = find_dp(device, "switch_led")
    if dp_switch is None:
        return None
    extra: dict[str, Any] = {"switch": ("switch_led", dp_switch)}
    if has("work_mode"):
        extra["mode"] = ("work_mode", find_dp(device, "work_mode"))
    for key, codes in (
        ("bright", ("bright_value_v2", "bright_value")),
        ("temp", ("temp_value_v2", "temp_value")),
    ):
        for code in codes:
            if has(code) and find_dp(device, code):
                rng = _range(device, code)
                extra[key] = (code, find_dp(device, code), int(rng.get("min", 0)), int(rng.get("max", 1000)))
                break
    for code in ("colour_data_v2", "colour_data"):
        if has(code) and find_dp(device, code):
            rng = _range(device, code)
            s_max = int(((rng.get("s") or {}).get("max")) or (1000 if code.endswith("v2") else 255))
            extra["colour"] = (code, find_dp(device, code), s_max)
            break
    return EntityDesc("light", "switch_led", dp_switch, None, extra=extra)


def _is_fan(device: dict[str, Any]) -> bool:
    if device.get("category") in FAN_CATEGORIES:
        return True
    # Some Tuya products use a non-standard category for the same DP layout.
    name = f"{device.get('name') or ''} {device.get('product_name') or ''}".lower()
    if "fan" not in name:
        return False
    has = lambda code: code in device.get("status", {}) or code in device.get("functions", {})  # noqa: E731
    return any(has(code) for code in FAN_SWITCH_CODES) and any(has(code) for code in FAN_SPEED_CODES)


def _fan_descs(device: dict[str, Any]) -> list[EntityDesc]:
    profile = FAN_PROFILES.get(device.get("product_id") or "") or {}
    switch = _first_dp(device, FAN_SWITCH_CODES)
    if switch is None and profile.get("switch"):
        switch = (profile["switch"][0], profile["switch"][1])
    speed = _first_dp(device, FAN_SPEED_CODES)
    speed_range: tuple[int, int] | None = None
    if speed is not None:
        rng = _range(device, speed[0])
        try:
            speed_range = (int(rng.get("min")), int(rng.get("max")))
        except (TypeError, ValueError):
            speed_range = None
    elif profile.get("speed"):
        code, dp, low, high = profile["speed"]
        speed = (code, dp)
        speed_range = (low, high)
    if switch is None and speed is None:
        return []
    extra: dict[str, Any] = {}
    if switch is not None:
        extra["switch"] = (switch[0], switch[1])
    if speed is not None:
        low, high = speed_range or (1, 5)
        if high < low:
            low, high = high, low
        if high == low:
            high = low + 1
        extra["speed"] = (speed[0], speed[1], low, high)

    descs = [
        EntityDesc(
            "fan",
            "",
            switch[1] if switch else speed[1],
            None,
            extra=extra,
            key_override="fan",
        )
    ]
    child_lock_dp = find_dp(device, "child_lock")
    if child_lock_dp is None and profile.get("child_lock"):
        child_lock_dp = profile["child_lock"][1]
    if child_lock_dp is not None:
        descs.append(EntityDesc("switch", "child_lock", child_lock_dp, "Child lock", entity_category="config"))
    descs.extend(_sensor_descs(device))
    return descs


def _lock_descs(device: dict[str, Any]) -> list[EntityDesc]:
    """Entities for a Tuya category `ms` WiFi door lock.

    The lock exposes unlock counters (incremented per unlock method), an alarm
    enum, battery state, a hijack flag and doorbell/unlock-request events. There
    is no writable lock/unlock DP, so only read-only status/event entities are
    created.
    """
    status = device.get("status", {})
    functions = device.get("functions", {})
    has = lambda code: code in status or code in functions  # noqa: E731
    descs: list[EntityDesc] = []

    unlock_sources: list[dict[str, Any]] = []
    for code, event_type in UNLOCK_EVENT_CODES.items():
        if not has(code):
            continue
        dp = find_dp(device, code)
        if dp is None:
            continue
        unlock_sources.append({"code": code, "dp_id": dp, "event_type": event_type})
    if unlock_sources:
        descs.append(
            EntityDesc(
                "event",
                "unlock",
                None,
                "Unlock",
                extra={
                    "sources": unlock_sources,
                    "event_types": [source["event_type"] for source in unlock_sources],
                },
            )
        )

    doorbell_dp = find_dp(device, "doorbell") if has("doorbell") else None
    if doorbell_dp is not None:
        descs.append(
            EntityDesc(
                "event",
                "doorbell",
                doorbell_dp,
                "Doorbell",
                device_class="doorbell",
                extra={
                    "sources": [{"code": "doorbell", "dp_id": doorbell_dp, "event_type": "ring"}],
                    "event_types": ["ring"],
                },
            )
        )

    alarm_dp = find_dp(device, "alarm_lock") if has("alarm_lock") else None
    if alarm_dp is not None:
        descs.append(
            EntityDesc(
                "sensor",
                "alarm_lock",
                alarm_dp,
                "Alert",
                device_class="enum",
                extra={
                    "enum": True,
                    "options": _enum_options(device, "alarm_lock", ALARM_LOCK_DEFAULT_OPTIONS),
                },
            )
        )

    battery_dp = find_dp(device, "battery_state") if has("battery_state") else None
    if battery_dp is not None:
        descs.append(
            EntityDesc(
                "sensor",
                "battery_state",
                battery_dp,
                "Battery state",
                device_class="enum",
                entity_category="diagnostic",
                extra={
                    "enum": True,
                    "options": _enum_options(device, "battery_state", BATTERY_STATE_DEFAULT_OPTIONS),
                },
            )
        )

    level_dp = find_dp(device, "residual_electricity") if has("residual_electricity") else None
    if level_dp is not None:
        descs.append(
            EntityDesc(
                "sensor",
                "residual_electricity",
                level_dp,
                "Battery level",
                device_class="battery",
                unit="%",
                state_class="measurement",
                entity_category="diagnostic",
            )
        )

    hijack_dp = find_dp(device, "hijack") if has("hijack") else None
    if hijack_dp is not None:
        descs.append(
            EntityDesc(
                "binary_sensor",
                "hijack",
                hijack_dp,
                "Hijack",
                device_class="safety",
            )
        )

    return descs


def _sensor_descs(device: dict[str, Any]) -> list[EntityDesc]:
    status = device.get("status", {})
    ranges = device.get("status_range", {})
    descs: list[EntityDesc] = []
    for code, (name, dc, unit, sc) in SENSOR_CODES.items():
        if code not in status:
            continue
        dp = find_dp(device, code)
        if dp is None:
            continue
        info = _values((ranges.get(code) or {}).get("values"))
        scale = int(info.get("scale", 0) or 0)
        extra = {}
        if code == "cur_current" and (info.get("unit") or "mA") == "mA":
            extra["divide"] = 1000
        descs.append(EntityDesc("sensor", code, dp, name, dc, unit, sc, scale=scale, extra=extra))
    return descs


def build_descriptions(device: dict[str, Any]) -> list[EntityDesc]:
    """Entities supported locally for this device."""
    if device.get("sub"):
        return []
    if device.get("category") in LOCK_CATEGORIES:
        lock_descs = _lock_descs(device)
        if lock_descs:
            return lock_descs
    if device.get("category") in LIGHT_CATEGORIES:
        light = _light_desc(device)
        return [light] if light else []
    if _is_fan(device):
        fan_descs = _fan_descs(device)
        if fan_descs:
            return fan_descs

    status = device.get("status", {})
    functions = device.get("functions", {})
    descs: list[EntityDesc] = []

    for code in SWITCH_CODES:
        if code not in status and code not in functions:
            continue
        dp = find_dp(device, code)
        if dp is None:
            continue
        if code == "child_lock":
            descs.append(EntityDesc("switch", code, dp, "Child lock", entity_category="config"))
        else:
            dc = "outlet" if device.get("category") in OUTLET_CATEGORIES else "switch"
            descs.append(EntityDesc("switch", code, dp, "Switch", device_class=dc))

    switches = [d for d in descs if d.platform == "switch" and d.code != "child_lock"]
    if len(switches) > 1:
        for d in switches:
            num = d.code.rsplit("_", 1)[-1]
            d.extra["number"] = num if num.isdigit() else None

    descs.extend(_sensor_descs(device))
    return descs


def match_event_source(
    sources: list[dict[str, Any]],
    changed: frozenset[str] | set[str],
    values: dict[str, Any],
) -> tuple[str, str, Any] | None:
    """Return (event_type, code, value) for the first changed trigger source."""
    for source in sources:
        code = source["code"]
        if code in changed and values.get(code):
            return source["event_type"], code, values[code]
    return None


def scaled(desc: EntityDesc, raw: Any) -> float | None:
    if raw is None or isinstance(raw, bool):
        return None
    try:
        value = float(raw) / (10**desc.scale)
    except (TypeError, ValueError):
        return None
    if desc.extra.get("divide"):
        value = value / desc.extra["divide"]
    return round(value, 3)
