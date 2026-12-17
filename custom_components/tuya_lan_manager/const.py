"""Constants for Tuya LAN Manager."""

from __future__ import annotations

import logging

DOMAIN = "tuya_lan_manager"
LOGGER = logging.getLogger(__package__)

PANEL_URL = "tuya-lan"
PANEL_COMPONENT = "tuya-lan-manager-panel"
PANEL_STATIC_URL = f"/{DOMAIN}_static"

STORAGE_KEY = f"{DOMAIN}.data"
STORAGE_VERSION = 1

# Config entry data. Up to 0.5.x an entry could also read the keys from the core
# Tuya integration (source "tuya_entry"); such entries are asked to log in again.
CONF_SOURCE = "source"
SOURCE_QR = "qr"

# Own Smart Life login (QR code)
CONF_USER_CODE = "user_code"
CONF_TOKEN_INFO = "token_info"
CONF_TERMINAL_ID = "terminal_id"
CONF_ENDPOINT = "endpoint"
TUYA_CLIENT_ID = "HA_3y9q4ak7g4ephrvke"
TUYA_SCHEMA = "haauthorize"

# Local protocol
UDP_PORTS = (6666, 6667, 7000)
LOCAL_TCP_PORT = 6668
PROBE_VERSIONS = (3.3, 3.4, 3.5, 3.1)
PROBE_TIMEOUT = 3

# Tuya categories of battery devices that sleep and are rarely reachable on the LAN
SLEEPY_CATEGORIES = {
    "wsdcg",  # temperature & humidity sensor
    "mcs",  # door/window contact
    "pir",  # motion sensor
    "ywbj",  # smoke detector
    "rqbj",  # gas detector
    "sj",  # water leak
    "wkcz",
    "zd",  # vibration
    "ldcg",  # light sensor
    "co2bj",
    "sos",
    "ms",  # WiFi door lock: battery powered, sleeps between events
}

# Categories whose entities are driven by Tuya cloud push (works while the
# device sleeps and usually has no reachable LAN address).
CLOUD_PUSH_CATEGORIES = {"ms"}
