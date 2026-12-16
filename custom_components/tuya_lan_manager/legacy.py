"""Pure helpers for matching existing tuya_local registry entities.

Kept free of Home Assistant imports so they can be unit tested directly.
"""

from __future__ import annotations

from typing import Any


def select_legacy_entity(
    desc: Any,
    candidates: list[dict[str, Any]],
    used_ids: set[str],
) -> dict[str, Any] | None:
    """Pick the matching old tuya_local registry entry for an EntityDesc."""
    platform = desc.platform
    key = desc.key
    code = desc.code or ""
    number = desc.extra.get("number")
    name = (desc.name or "").lower()
    domain = platform
    available = [
        c
        for c in candidates
        if c.get("platform") == "tuya_local"
        and c.get("entity_id") not in used_ids
        and str(c.get("entity_id", "")).startswith(f"{domain}.")
    ]
    if not available:
        return None

    def suffix(c: dict[str, Any]) -> str:
        return str(c.get("suffix") or c.get("unique_id") or "")

    if platform == "fan":
        for c in available:
            if suffix(c) == "fan":
                return c
        return available[0] if len(available) == 1 else None

    if platform == "light":
        for c in available:
            if suffix(c) in ("light", "switch_led"):
                return c
        return available[0] if len(available) == 1 else None

    if platform == "sensor":
        for c in available:
            if code and (suffix(c).endswith(code) or code in suffix(c)):
                return c
        return None

    if platform != "switch":
        return None

    if key == "child_lock":
        for c in available:
            if "child_lock" in suffix(c):
                return c
        return None

    if number:
        n = str(number)
        for c in available:
            s = suffix(c)
            if s == f"switch_switch_{n}" or s.endswith(f"switch_{n}") or s.endswith(f"_{n}"):
                return c
        for c in available:
            orig = str(c.get("original_name") or "").lower()
            if orig.endswith(f" {n}") or orig == n:
                return c
        return None

    # Main switch: on multi-gang switches the old tuya_local entity is called
    # "main_switch"; for a single-switch device it is the only switch left.
    for c in available:
        if "main_switch" in suffix(c):
            return c
        orig = str(c.get("original_name") or "").lower()
        if orig == "main switch":
            return c
    if len(available) == 1:
        return available[0]
    for c in available:
        if suffix(c) == code:
            return c
    if name:
        for c in available:
            if str(c.get("original_name") or "").lower() == name:
                return c
    return None
