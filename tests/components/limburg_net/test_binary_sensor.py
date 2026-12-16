"""Tests for the Limburg.net collection today/tomorrow binary sensors."""
from __future__ import annotations

from datetime import date, datetime
from types import SimpleNamespace

import pytest
from homeassistant.util import dt as dt_util

from custom_components.limburg_net.binary_sensor import (
    LimburgNetDayBinarySensor,
    async_setup_entry,
)
from custom_components.limburg_net.const import get_waste_type_icon


class _FakeCoordinator:
    """Minimal stand-in exposing only what the binary sensors read."""

    def __init__(self, data):
        self.data = data


def _binary_sensor(data, day_offset, language="en"):
    sensor = LimburgNetDayBinarySensor(
        _FakeCoordinator(data),
        SimpleNamespace(entry_id="entry123", title="Test Street 1"),
        day_offset,
        "collection_today",
        "collection_today",
    )
    sensor.hass = SimpleNamespace(config=SimpleNamespace(language=language))
    return sensor


@pytest.fixture(autouse=True)
def _frozen_now(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(dt_util, "now", lambda: datetime(2026, 8, 20))


def test_on_when_collection_today():
    sensor = _binary_sensor({"PMD": [date(2026, 8, 20)]}, day_offset=0)

    assert sensor.is_on is True


def test_off_when_no_collection_today():
    sensor = _binary_sensor({"PMD": [date(2026, 8, 21)]}, day_offset=0)

    assert sensor.is_on is False
    assert sensor.extra_state_attributes == {"waste_types": []}
    assert sensor.icon == "mdi:calendar-remove-outline"


def test_uses_day_offset_for_tomorrow():
    sensor = _binary_sensor({"PMD": [date(2026, 8, 21)]}, day_offset=1)

    assert sensor.is_on is True
    assert sensor.icon == get_waste_type_icon("PMD")


def test_waste_types_attribute_is_localized():
    data = {"PMD": [date(2026, 8, 20)], "Huisvuil": [date(2026, 8, 20)]}

    assert _binary_sensor(data, 0).extra_state_attributes == {
        "waste_types": ["Residual waste", "PMD"]
    }
    assert _binary_sensor(data, 0, language="nl-BE").extra_state_attributes == {
        "waste_types": ["Huisvuil", "PMD"]
    }
    assert _binary_sensor(data, 0).icon == "mdi:trash-can"


async def test_async_setup_entry_adds_today_and_tomorrow():
    entry = SimpleNamespace(
        entry_id="entry123", title="Test Street 1", runtime_data=_FakeCoordinator({})
    )
    added: list = []

    await async_setup_entry(hass=None, entry=entry, async_add_entities=added.extend)

    assert [e._day_offset for e in added] == [0, 1]
    assert [e.unique_id for e in added] == [
        "entry123_collection_today",
        "entry123_collection_tomorrow",
    ]
