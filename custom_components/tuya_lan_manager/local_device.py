"""Persistent local connection to one Tuya device (one worker thread per device).

tinytuya is blocking and not thread-safe, so every device gets its own thread that
owns the socket: it reads pushed status updates, sends queued commands and keeps
the connection alive with heartbeats. Results are handed to Home Assistant via
the dispatcher (thread-safe).
"""

from __future__ import annotations

import queue
import threading
import time
from collections.abc import Callable
from typing import Any

from .const import LOGGER

RECEIVE_TIMEOUT = 0.25  # how long one receive() may block; also the max command latency
HEARTBEAT_INTERVAL = 9
CONNECT_TIMEOUT = 5
BACKOFF_MIN = 5
BACKOFF_MAX = 60


class LocalDevice(threading.Thread):
    """Keeps one device connected and mirrors its DPs."""

    def __init__(
        self,
        dev_id: str,
        ip: str,
        key: str,
        version: str,
        on_dps: Callable[[str, dict[str, Any], bool], None],
        on_state: Callable[[str, bool, str | None], None],
    ) -> None:
        super().__init__(name=f"tuya_local_{dev_id}", daemon=True)
        self.dev_id = dev_id
        self.ip = ip
        self.key = key
        self.version = version
        self._on_dps = on_dps
        self._on_state = on_state
        self._queue: queue.Queue[dict[str, Any]] = queue.Queue()
        self._stop_event = threading.Event()
        self.connected = False
        self.last_error: str | None = None
        self.last_update: float | None = None

    # --- called from Home Assistant -------------------------------------------------
    def send(self, dps: dict[str, Any]) -> bool:
        """Queue a command. Returns False when not connected (caller may fall back to cloud)."""
        if not self.connected:
            return False
        self._queue.put({str(k): v for k, v in dps.items()})
        return True

    def stop(self) -> None:
        self._stop_event.set()

    # --- worker thread ---------------------------------------------------------------
    def _set_connected(self, value: bool, error: str | None = None) -> None:
        if value != self.connected or error != self.last_error:
            self.connected = value
            self.last_error = error
            self._on_state(self.dev_id, value, error)

    def _emit(self, dps: dict[str, Any], full: bool = False) -> None:
        self.last_update = time.time()
        self._on_dps(self.dev_id, dps, full)

    def run(self) -> None:
        import tinytuya  # noqa: PLC0415

        backoff = BACKOFF_MIN
        while not self._stop_event.is_set():
            dev = None
            try:
                dev = tinytuya.Device(
                    self.dev_id,
                    self.ip,
                    self.key,
                    version=float(self.version),
                    connection_timeout=CONNECT_TIMEOUT,
                    persist=True,
                )
                dev.set_socketRetryLimit(1)
                data = dev.status()
                if not data or "dps" not in data:
                    raise ConnectionError((data or {}).get("Error") or "no status from device")
                self._set_connected(True)
                self._emit(data["dps"], full=True)
                backoff = BACKOFF_MIN
                dev.set_socketTimeout(RECEIVE_TIMEOUT)
                last_heartbeat = time.monotonic()

                while not self._stop_event.is_set():
                    # 1. outgoing commands
                    while True:
                        try:
                            cmd = self._queue.get_nowait()
                        except queue.Empty:
                            break
                        result = dev.set_multiple_values(cmd, nowait=True)
                        if isinstance(result, dict) and result.get("Err"):
                            raise ConnectionError(f"send failed: {result.get('Error')}")
                        last_heartbeat = time.monotonic()
                    # 2. incoming status pushes (None on timeout)
                    data = dev.receive()
                    if data:
                        if "dps" in data:
                            self._emit(data["dps"])
                        elif data.get("Err") and data.get("Err") not in ("904",):
                            raise ConnectionError(f"{data.get('Err')}: {data.get('Error')}")
                    # 3. keep-alive
                    if time.monotonic() - last_heartbeat > HEARTBEAT_INTERVAL:
                        result = dev.heartbeat(nowait=True)
                        if isinstance(result, dict) and result.get("Err"):
                            raise ConnectionError(f"heartbeat failed: {result.get('Error')}")
                        last_heartbeat = time.monotonic()
            except Exception as err:  # noqa: BLE001 - any failure means: reconnect
                LOGGER.debug("Local connection %s (%s) lost: %s", self.dev_id, self.ip, err)
                self._set_connected(False, str(err))
            finally:
                if dev is not None:
                    try:
                        dev.close()
                    except Exception:  # noqa: BLE001
                        pass
            self._stop_event.wait(backoff)
            backoff = min(backoff * 2, BACKOFF_MAX)
        self._set_connected(False, "stopped")
