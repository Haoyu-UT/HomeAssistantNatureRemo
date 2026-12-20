"""Tests for the diagnostics download."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any

import pytest

from custom_components.nature_remo import api as api_module
from custom_components.nature_remo.diagnostics import async_get_config_entry_diagnostics

ENTRY = SimpleNamespace(data={"token": "secret-token", "lights": {"light-1": {}}})
PROJECTOR = {
    "id": "projector-0000-0001",
    "type": "LIGHT_PROJECTOR",
    "light_projector": {"layout": {"templates": [{"name": "power"}]}},
}
LOCK = {
    "id": "lock-0000-0001",
    "type": "BLE",
    "ble": {"addr": "secret-addr", "sesame": {"uuid": "secret-uuid"}},
}


def serve(monkeypatch: pytest.MonkeyPatch, responses: dict[str, Any]) -> list[str]:
    """Answer requests by path with (status, body); returns the paths requested."""
    requested: list[str] = []

    def get(session: Any, url: str) -> SimpleNamespace:
        path = url.removeprefix(api_module.BASE_URL)
        requested.append(path)
        status_code, body = responses[path]
        return SimpleNamespace(status_code=status_code, json=lambda: json.loads(body))

    monkeypatch.setattr(api_module, "blocking_get", get)
    return requested


async def test_current_responses_are_included_undecoded(
    monkeypatch: pytest.MonkeyPatch,
    appliances_payload: list[dict[str, Any]],
    devices_payload: list[dict[str, Any]],
) -> None:
    """Unsupported appliances appear in full, and each download asks anew."""
    requested = serve(
        monkeypatch,
        {
            "/1/appliances": (200, json.dumps([*appliances_payload, PROJECTOR, LOCK])),
            "/1/devices": (200, json.dumps(devices_payload)),
        },
    )
    for _ in range(2):
        result = await async_get_config_entry_diagnostics(None, ENTRY)
    assert sorted(requested) == ["/1/appliances"] * 2 + ["/1/devices"] * 2

    appliances = result["api"]["/1/appliances"]["response"]
    assert appliances[-2] == PROJECTOR
    assert appliances[-1]["type"] == "BLE"
    device = result["api"]["/1/devices"]["response"][0]
    # A field the models leave out.
    assert device["firmware_version"] == devices_payload[0]["firmware_version"]

    dumped = json.dumps(result)
    assert "secret" not in dumped
    for device in devices_payload:
        assert device["mac_address"] not in dumped
        assert device["serial_number"] not in dumped


async def test_a_failed_request_is_reported_in_the_file(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The file is wanted most when something fails, so it must still be made."""
    serve(monkeypatch, {"/1/appliances": (500, ""), "/1/devices": (200, "<html>")})
    result = await async_get_config_entry_diagnostics(None, ENTRY)
    assert "500" in result["api"]["/1/appliances"]["error"]
    assert "JSONDecodeError" in result["api"]["/1/devices"]["error"]
