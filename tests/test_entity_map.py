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


def lock_device() -> dict:
    return {
        "id": "d7653357b11c70ccccx5na",
        "name": " WiFi lock",
        "product_id": "rsxh9eyodano7sza",
        "product_name": " WiFi lock",
        "category": "ms",
        "sub": False,
        "status": {
            "unlock_fingerprint": 109,
            "unlock_password": 201,
            "unlock_temporary": 0,
            "unlock_dynamic": 0,
            "unlock_card": 302,
            "unlock_key": 0,
            "alarm_lock": "wrong_finger",
            "unlock_request": 0,
            "battery_state": "high",
            "residual_electricity": 0,
            "unlock_app": 1,
            "hijack": False,
            "doorbell": True,
        },
        "functions": {},
        "status_range": {
            "alarm_lock": {
                "type": "Enum",
                "values": '{"range":["wrong_finger","wrong_password","wrong_card","pry","low_battery"]}',
            },
            "battery_state": {
                "type": "Enum",
                "values": '{"range":["high","medium","low","poweroff"]}',
            },
        },
        "dps": {
            "1": {"code": "unlock_fingerprint"},
            "2": {"code": "unlock_password"},
            "3": {"code": "unlock_temporary"},
            "4": {"code": "unlock_dynamic"},
            "5": {"code": "unlock_card"},
            "7": {"code": "unlock_key"},
            "8": {"code": "alarm_lock"},
            "9": {"code": "unlock_request"},
            "11": {"code": "battery_state"},
            "12": {"code": "residual_electricity"},
            "15": {"code": "unlock_app"},
            "16": {"code": "hijack"},
            "19": {"code": "doorbell"},
        },
    }


def test_lock_descriptions_expose_events_sensors_and_hijack() -> None:
    descs = {d.key: d for d in entity_map.build_descriptions(lock_device())}
    assert set(descs) == {
        "unlock",
        "doorbell",
        "alarm_lock",
        "battery_state",
        "residual_electricity",
        "hijack",
    }
    assert descs["doorbell"].platform == "event"
    assert descs["doorbell"].dp_id == "19"
    assert descs["doorbell"].device_class == "doorbell"
    assert descs["doorbell"].extra["event_types"] == ["ring"]

    unlock = descs["unlock"]
    assert unlock.platform == "event"
    assert unlock.extra["event_types"] == [
        "fingerprint",
        "password",
        "temporary_password",
        "dynamic_password",
        "card",
        "key",
        "app",
    ]
    assert {source["code"]: source["dp_id"] for source in unlock.extra["sources"]} == {
        "unlock_fingerprint": "1",
        "unlock_password": "2",
        "unlock_temporary": "3",
        "unlock_dynamic": "4",
        "unlock_card": "5",
        "unlock_key": "7",
        "unlock_app": "15",
    }

    alert = descs["alarm_lock"]
    assert alert.platform == "sensor"
    assert alert.extra["enum"] is True
    assert alert.extra["options"] == [
        "wrong_finger",
        "wrong_password",
        "wrong_card",
        "pry",
        "low_battery",
    ]

    battery = descs["battery_state"]
    assert battery.extra["options"] == ["high", "medium", "low", "poweroff"]
    assert battery.entity_category == "diagnostic"

    level = descs["residual_electricity"]
    assert level.device_class == "battery"
    assert level.unit == "%"

    hijack = descs["hijack"]
    assert hijack.platform == "binary_sensor"
    assert hijack.dp_id == "16"
    assert hijack.device_class == "safety"


def test_event_source_matching_fires_only_on_changed_truthy_dp() -> None:
    descs = {d.key: d for d in entity_map.build_descriptions(lock_device())}
    unlock_sources = descs["unlock"].extra["sources"]
    assert entity_map.match_event_source(
        unlock_sources, {"unlock_fingerprint"}, {"unlock_fingerprint": 110}
    ) == ("fingerprint", "unlock_fingerprint", 110)
    # A counter reset to 0 (or an unrelated DP) must not fire an unlock event.
    assert entity_map.match_event_source(
        unlock_sources, {"unlock_fingerprint"}, {"unlock_fingerprint": 0}
    ) is None
    assert entity_map.match_event_source(
        unlock_sources, {"battery_state"}, {"unlock_fingerprint": 110}
    ) is None
    doorbell_sources = descs["doorbell"].extra["sources"]
    assert entity_map.match_event_source(
        doorbell_sources, {"doorbell"}, {"doorbell": True}
    ) == ("ring", "doorbell", True)
    assert entity_map.match_event_source(
        doorbell_sources, {"doorbell"}, {"doorbell": False}
    ) is None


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
