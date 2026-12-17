"""Unit tests for the pure device mapping / fan speed helpers."""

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


def fan_device() -> dict:
    return {
        "id": "d7f72d310bb5a7b269rhia",
        "name": "Fan Regulator 7",
        "product_name": "Fan Regulator",
        "category": "fs",
        "sub": False,
        "status": {"switch": False, "speed": 3, "child_lock": False},
        "functions": {
            "switch": {"type": "Boolean", "values": "{}"},
            "speed": {
                "type": "Integer",
                "values": '{"min":1,"max":5,"scale":0,"step":1}',
            },
            "child_lock": {"type": "Boolean", "values": "{}"},
        },
        "status_range": {
            "speed": {
                "type": "Integer",
                "values": '{"min":1,"max":5,"scale":0,"step":1}',
            }
        },
        "dps": {
            "1": {"code": "switch"},
            "3": {"code": "speed"},
            "14": {"code": "child_lock"},
        },
    }


def multi_switch_device() -> dict:
    return {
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


def test_fan_description_maps_switch_speed_and_child_lock() -> None:
    descs = entity_map.build_descriptions(fan_device())
    assert [d.platform for d in descs] == ["fan", "switch"]

    fan = descs[0]
    assert fan.key == "fan"
    assert fan.code == ""  # cloud fans use unique_id tuya.<device_id>
    assert fan.dp_id == "1"
    assert fan.extra["switch"] == ("switch", "1")
    assert fan.extra["speed"] == ("speed", "3", 1, 5)

    child_lock = descs[1]
    assert child_lock.key == "child_lock"
    assert child_lock.dp_id == "14"
    assert child_lock.entity_category == "config"


def test_minimal_cloud_fan_model_uses_homemate_profile() -> None:
    # The Tuya cloud model for this product only reports DP 1 switch; DP 3
    # speed and DP 14 child lock exist locally.
    device = {
        "id": "d7f72d310bb5a7b269rhia",
        "name": "Fan Regulator 7",
        "product_id": "ewdmma4uccqydpmj",
        "product_name": "Fan Regulator",
        "category": "fs",
        "sub": False,
        "status": {"switch": False},
        "functions": {"switch": {"type": "Boolean", "values": "{}"}},
        "status_range": {"switch": {"type": "Boolean", "values": "{}"}},
        "dps": {"1": {"code": "switch"}},
    }
    descs = entity_map.build_descriptions(device)
    assert [d.platform for d in descs] == ["fan", "switch"]
    assert descs[0].extra["switch"] == ("switch", "1")
    assert descs[0].extra["speed"] == ("speed", "3", 1, 5)
    assert descs[1].key == "child_lock"
    assert descs[1].dp_id == "14"


def test_fan_does_not_create_duplicate_switch_for_switch_dp() -> None:
    descs = entity_map.build_descriptions(fan_device())
    plain_switches = [d for d in descs if d.platform == "switch" and d.key != "child_lock"]
    assert plain_switches == []


def test_fan_detection_falls_back_to_product_name() -> None:
    device = fan_device()
    device["category"] = "unknown_cat"
    descs = entity_map.build_descriptions(device)
    assert descs and descs[0].platform == "fan"


def test_multi_switch_descriptions_number_the_gangs() -> None:
    descs = entity_map.build_descriptions(multi_switch_device())
    switches = {d.key: d for d in descs}
    assert set(switches) == {"switch", "switch_1", "switch_2", "switch_3", "switch_4"}
    for n in range(1, 5):
        assert switches[f"switch_{n}"].extra["number"] == str(n)
    assert not switches["switch"].extra.get("number")


def test_fan_speed_percentage_round_trip() -> None:
    assert [entity_map.fan_speed_percentage(v, 1, 5) for v in range(1, 6)] == [20, 40, 60, 80, 100]
    assert entity_map.fan_speed_percentage(None, 1, 5) is None
    assert entity_map.fan_speed_percentage(False, 1, 5) is None
    assert entity_map.fan_percentage_to_speed(20, 1, 5) == 1
    assert entity_map.fan_percentage_to_speed(40, 1, 5) == 2
    assert entity_map.fan_percentage_to_speed(60, 1, 5) == 3
    assert entity_map.fan_percentage_to_speed(80, 1, 5) == 4
    assert entity_map.fan_percentage_to_speed(100, 1, 5) == 5
    assert entity_map.fan_percentage_to_speed(1, 1, 5) == 1
    assert entity_map.fan_percentage_to_speed(99, 1, 5) == 5
