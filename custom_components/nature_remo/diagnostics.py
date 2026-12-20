"""Diagnostics for the nature_remo integration."""

from __future__ import annotations

import asyncio
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .api import GET_APPLIANCES, GET_DEVICES, Endpoint, RemoAPI
from .const import CONF_TOKEN

# Matched by key at any depth, also in appliances the integration does not support.
# Names and ids are kept: they are what a report refers to an appliance by, and an
# id is of no use without the token.
TO_REDACT = {
    CONF_TOKEN,
    "addr",
    "bd_address",
    "bt_mac_address",
    "commissionee_fabrics",
    "identifier",
    "ip",
    "mac_address",
    "serial_number",
    "sesame",
    "sub_bd_address",
    "url",
    "users",
}


async def _fetch(api: RemoAPI, endpoint: Endpoint) -> dict[str, Any]:
    """The current response of ``endpoint``, or why there is none.

    A failure is part of the diagnosis, so it must not prevent the download.
    """
    try:
        return {"response": await api.fetch_raw(endpoint)}
    except (HomeAssistantError, ValueError) as err:
        return {"error": f"{type(err).__name__}: {err}"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return what the API serves right now, as it was before decoding."""
    # Not the client in hass.data, which is missing when setup has failed.
    api = RemoAPI(entry.data[CONF_TOKEN])
    endpoints = (GET_APPLIANCES, GET_DEVICES)
    responses = await asyncio.gather(*(_fetch(api, item) for item in endpoints))
    return async_redact_data(
        {
            "config_entry": dict(entry.data),
            "api": {
                endpoint.path: response
                for endpoint, response in zip(endpoints, responses, strict=True)
            },
        },
        TO_REDACT,
    )
