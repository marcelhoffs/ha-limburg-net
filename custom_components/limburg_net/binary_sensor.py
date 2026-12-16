"""Binary sensor platform for the Limburg.net Afvalkalender integration."""
from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import LimburgNetConfigEntry
from .entity import LimburgNetDayEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: LimburgNetConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the Limburg.net collection today/tomorrow binary sensors."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            LimburgNetDayBinarySensor(
                coordinator,
                entry,
                day_offset=0,
                translation_key="collection_today",
                unique_suffix="collection_today",
            ),
            LimburgNetDayBinarySensor(
                coordinator,
                entry,
                day_offset=1,
                translation_key="collection_tomorrow",
                unique_suffix="collection_tomorrow",
            ),
        ]
    )


class LimburgNetDayBinarySensor(LimburgNetDayEntity, BinarySensorEntity):
    """On when any waste type is collected on a given day."""

    @property
    def icon(self) -> str:
        # Fixed, so both sensors look the same in alert badges whatever is collected.
        return "mdi:trash-can"

    @property
    def is_on(self) -> bool:
        return bool(self._collected_types)
