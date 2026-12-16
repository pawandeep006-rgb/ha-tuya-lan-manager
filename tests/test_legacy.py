"""Unit tests for matching old tuya_local entity registry entries."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


entity_map = _load("entity_map", "custom_components/tuya_lan_manager/entity_map.py")
legacy = _load("legacy", "custom_components/tuya_lan_manager/legacy.py")

DESCS = entity_map.build_descriptions(
    {
        "id": "d7362d514894decfe5flhp",
        "name": "4 Switch 6",
        "product_name": "4Gang Switch",
        "category": "kg",
        "sub": False,
        "status": {
            "switch": False,
            "switch_1": False,
            "switch_2": False,
            "switch_3": False,
            "switch_4": False,
        },
        "functions": {},
        "status_range": {},
        "dps": {
            "1": {"code": "switch_1"},
            "2": {"code": "switch_2"},
            "3": {"code": "switch_3"},
            "4": {"code": "switch_4"},
            "13": {"code": "switch"},
        },
    }
)
SWITCHES = {d.key: d for d in DESCS}


def candidates():
    out = [
        {
            "entity_id": "switch.4_switch_6_main_switch",
            "unique_id": "d7362d514894decfe5flhp-switch_main_switch",
            "suffix": "switch_main_switch",
            "platform": "tuya_local",
            "original_name": "Main switch",
        }
    ]
    for n in range(1, 5):
        out.append(
            {
                "entity_id": f"switch.4_switch_6_switch_{n}",
                "unique_id": f"d7362d514894decfe5flhp-switch_switch_{n}",
                "suffix": f"switch_switch_{n}",
                "platform": "tuya_local",
                "original_name": f"Switch {n}",
            }
        )
    return out


def test_matches_each_gang_switch() -> None:
    used: set[str] = set()
    for key in ("switch_1", "switch_2", "switch_3", "switch_4"):
        match = legacy.select_legacy_entity(SWITCHES[key], candidates(), used)
        assert match is not None
        assert match["entity_id"] == f"switch.4_switch_6_{key}"
        used.add(match["entity_id"])


def test_matches_main_switch_separately() -> None:
    match = legacy.select_legacy_entity(SWITCHES["switch"], candidates(), set())
    assert match is not None
    assert match["entity_id"] == "switch.4_switch_6_main_switch"


def test_does_not_reuse_used_entity() -> None:
    used = {"switch.4_switch_6_switch_1"}
    match = legacy.select_legacy_entity(SWITCHES["switch_1"], candidates(), used)
    assert match is None


def test_matches_fan_entity() -> None:
    fan_desc = entity_map.build_descriptions(
        {
            "id": "d7f72d310bb5a7b269rhia",
            "name": "Fan Regulator 7",
            "product_name": "Fan Regulator",
            "category": "fs",
            "sub": False,
            "status": {"switch": False, "speed": 3},
            "functions": {},
            "status_range": {},
            "dps": {"1": {"code": "switch"}, "3": {"code": "speed"}},
        }
    )[0]
    cands = [
        {
            "entity_id": "fan.fan_regulator_7_2",
            "unique_id": "d7f72d310bb5a7b269rhia-fan",
            "suffix": "fan",
            "platform": "tuya_local",
            "original_name": None,
        }
    ]
    match = legacy.select_legacy_entity(fan_desc, cands, set())
    assert match is not None
    assert match["entity_id"] == "fan.fan_regulator_7_2"
