"""Shared entity helpers for the Limburg.net Afvalkalender integration."""
from __future__ import annotations

from datetime import date, timedelta

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN, get_waste_type_icon, get_waste_type_name
from .coordinator import LimburgNetConfigEntry, LimburgNetCoordinator


def device_info(entry: LimburgNetConfigEntry) -> DeviceInfo:
    """Return the shared device info for this config entry's address."""
    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        manufacturer="Limburg.net",
        entry_type=DeviceEntryType.SERVICE,
    )


class LimburgNetDayEntity(CoordinatorEntity[LimburgNetCoordinator]):
    """Base for entities about which waste type(s) are collected on a given day."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: LimburgNetCoordinator,
        entry: LimburgNetConfigEntry,
        day_offset: int,
        translation_key: str,
        unique_suffix: str,
    ) -> None:
        super().__init__(coordinator)
        self._day_offset = day_offset
        self._attr_translation_key = translation_key
        self._attr_unique_id = f"{entry.entry_id}_{unique_suffix}"
        self._attr_device_info = device_info(entry)

    @property
    def _target_date(self) -> date:
        return dt_util.now().date() + timedelta(days=self._day_offset)

    @property
    def _collected_types(self) -> list[str]:
        target = self._target_date
        return sorted(
            waste_type
            for waste_type, dates in self.coordinator.data.items()
            if target in dates
        )

    @property
    def icon(self) -> str:
        types = self._collected_types
        if not types:
            return "mdi:calendar-remove-outline"
        if len(types) == 1:
            return get_waste_type_icon(types[0])
        return "mdi:trash-can"

    @property
    def extra_state_attributes(self) -> dict[str, list[str]]:
        language = self.hass.config.language
        return {
            "waste_types": [get_waste_type_name(t, language) for t in self._collected_types]
        }
