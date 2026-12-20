"""Data types of the Nature API, generated from its OpenAPI specification.

DO NOT EDIT BY HAND.  Regenerate with::

    python3 script/generate_models.py

Field names match the JSON wire format exactly (including ``tempUnit`` and
``fixedButtons``), which is what lets pydantic map a payload onto these
dataclasses without a name translation table.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TypeAlias


@dataclass
class AirConParams:
    air_direction: str
    air_direction_h: str
    air_volume: str
    button: str
    operation_mode: str
    temperature: str
    temperature_unit: str
    extra: dict[str, str] | None = None


@dataclass
class ButtonDBButton:
    image: str
    label: str
    name: str


@dataclass
class Device:
    id: str
    mac_address: str
    name: str


@dataclass
class EmptyObject:
    pass


@dataclass
class LightParams:
    button: str


@dataclass
class LightStateResponse:
    brightness: str
    last_button: str
    power: str


@dataclass
class RangeResponseMode:
    dir: list[str] | None
    dirh: list[str] | None
    temp: list[str] | None
    vol: list[str] | None


@dataclass
class Signal:
    id: str
    image: str
    name: str


Time: TypeAlias = str


@dataclass
class UserResponse:
    id: str
    nickname: str


@dataclass
class AirConRangeResponse:
    fixedButtons: list[str] | None
    modes: dict[str, RangeResponseMode] | None


@dataclass
class AirConResponse:
    range: AirConRangeResponse
    tempUnit: str


@dataclass
class AirconSettingsResponse:
    button: str
    dir: str
    dirh: str
    mode: str
    temp: str
    temp_unit: str
    updated_at: Time
    vol: str
    extra: dict[str, str] | None = None


@dataclass
class CoreSensorValue:
    created_at: Time
    val: float


@dataclass
class DeviceResponse:
    id: str
    mac_address: str
    name: str
    newest_events: dict[str, CoreSensorValue] | None


DeviceResponses: TypeAlias = list[DeviceResponse] | None


@dataclass
class ELPropertyResponse:
    epc: int
    name: str
    updated_at: Time
    val: str


@dataclass
class LightResponse:
    buttons: list[ButtonDBButton] | None
    state: LightStateResponse | None = None


@dataclass
class SmartMeterResponse:
    echonetlite_properties: list[ELPropertyResponse] | None


@dataclass
class ApplianceResponse:
    id: str
    nickname: str
    signals: list[Signal] | None
    type: str
    aircon: AirConResponse | None = None
    device: Device | None = None
    light: LightResponse | None = None
    settings: AirconSettingsResponse | None = None
    smart_meter: SmartMeterResponse | None = None


ApplianceResponses: TypeAlias = list[ApplianceResponse] | None
