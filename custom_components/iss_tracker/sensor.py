"""ISS Tracker sensors for Home Assistant."""
from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    UnitOfLength,
    UnitOfSpeed,
    DEGREE,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import DOMAIN, ISSDataCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up ISS Tracker sensors."""
    coordinator = hass.data[DOMAIN][entry.entry_id]

    async_add_entities([
        PeopleInSpaceSensor(coordinator, entry),
        ISSPositionSensor(coordinator, entry),
        ISSAltitudeSensor(coordinator, entry),
        ISSVelocitySensor(coordinator, entry),
        ISSVisibilitySensor(coordinator, entry),
    ])


class PeopleInSpaceSensor(CoordinatorEntity, SensorEntity):
    """Sensor for number of people currently in space."""

    _attr_has_entity_name = True
    _attr_name = "People in Space"
    _attr_icon = "mdi:account-group"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "people"

    def __init__(self, coordinator: ISSDataCoordinator, entry: ConfigEntry) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_people_in_space"

    @property
    def native_value(self) -> int | None:
        """Return the number of people in space."""
        data = self.coordinator.data
        if data and "astros" in data:
            return data["astros"].get("number")
        return None

    @property
    def extra_state_attributes(self) -> dict:
        """Return detailed crew info."""
        data = self.coordinator.data
        if not data or "astros" not in data:
            return {}

        people = data["astros"].get("people", [])
        crafts = {}
        for person in people:
            craft = person.get("craft", "Unknown")
            name = person.get("name", "Unknown")
            crafts.setdefault(craft, []).append(name)

        attrs = {
            "total": data["astros"].get("number", 0),
            "crew": people,
        }

        # Add per-craft breakdowns
        for craft, names in crafts.items():
            safe_key = craft.lower().replace(" ", "_")
            attrs[f"{safe_key}_count"] = len(names)
            attrs[f"{safe_key}_crew"] = names

        return attrs


class ISSPositionSensor(CoordinatorEntity, SensorEntity):
    """Sensor for ISS latitude/longitude."""

    _attr_has_entity_name = True
    _attr_name = "ISS Position"
    _attr_icon = "mdi:satellite-variant"

    def __init__(self, coordinator: ISSDataCoordinator, entry: ConfigEntry) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_iss_position"

    @property
    def native_value(self) -> str | None:
        """Return lat/lon as a string."""
        data = self.coordinator.data
        if data and "iss" in data:
            lat = data["iss"].get("latitude")
            lon = data["iss"].get("longitude")
            if lat is not None and lon is not None:
                return f"{lat:.4f}, {lon:.4f}"
        return None

    @property
    def extra_state_attributes(self) -> dict:
        """Return full ISS telemetry as attributes."""
        data = self.coordinator.data
        if not data or "iss" not in data:
            return {}

        iss = data["iss"]
        return {
            "latitude": round(iss.get("latitude", 0), 4),
            "longitude": round(iss.get("longitude", 0), 4),
            "altitude_km": round(iss.get("altitude", 0), 2),
            "altitude_miles": round(iss.get("altitude", 0) * 0.621371, 2),
            "velocity_kmh": round(iss.get("velocity", 0), 2),
            "velocity_mph": round(iss.get("velocity", 0) * 0.621371, 2),
            "visibility": iss.get("visibility"),
            "footprint_km": round(iss.get("footprint", 0), 2),
            "timestamp": iss.get("timestamp"),
        }


class ISSAltitudeSensor(CoordinatorEntity, SensorEntity):
    """Sensor for ISS altitude."""

    _attr_has_entity_name = True
    _attr_name = "ISS Altitude"
    _attr_icon = "mdi:arrow-expand-up"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "km"

    def __init__(self, coordinator: ISSDataCoordinator, entry: ConfigEntry) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_iss_altitude"

    @property
    def native_value(self) -> float | None:
        """Return altitude in km."""
        data = self.coordinator.data
        if data and "iss" in data:
            alt = data["iss"].get("altitude")
            if alt is not None:
                return round(alt, 2)
        return None

    @property
    def extra_state_attributes(self) -> dict:
        """Return altitude in miles too."""
        data = self.coordinator.data
        if data and "iss" in data:
            alt = data["iss"].get("altitude", 0)
            return {"altitude_miles": round(alt * 0.621371, 2)}
        return {}


class ISSVelocitySensor(CoordinatorEntity, SensorEntity):
    """Sensor for ISS velocity."""

    _attr_has_entity_name = True
    _attr_name = "ISS Velocity"
    _attr_icon = "mdi:speedometer"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "km/h"

    def __init__(self, coordinator: ISSDataCoordinator, entry: ConfigEntry) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_iss_velocity"

    @property
    def native_value(self) -> float | None:
        """Return velocity in km/h."""
        data = self.coordinator.data
        if data and "iss" in data:
            vel = data["iss"].get("velocity")
            if vel is not None:
                return round(vel, 2)
        return None

    @property
    def extra_state_attributes(self) -> dict:
        """Return velocity in mph too."""
        data = self.coordinator.data
        if data and "iss" in data:
            vel = data["iss"].get("velocity", 0)
            return {"velocity_mph": round(vel * 0.621371, 2)}
        return {}


class ISSVisibilitySensor(CoordinatorEntity, SensorEntity):
    """Sensor for ISS visibility (daylight/eclipsed)."""

    _attr_has_entity_name = True
    _attr_name = "ISS Visibility"
    _attr_icon = "mdi:eye"

    def __init__(self, coordinator: ISSDataCoordinator, entry: ConfigEntry) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_iss_visibility"

    @property
    def native_value(self) -> str | None:
        """Return visibility status."""
        data = self.coordinator.data
        if data and "iss" in data:
            return data["iss"].get("visibility")
        return None

    @property
    def icon(self) -> str:
        """Return icon based on visibility."""
        if self.native_value == "daylight":
            return "mdi:white-balance-sunny"
        return "mdi:weather-night"

    @property
    def extra_state_attributes(self) -> dict:
        """Return footprint info."""
        data = self.coordinator.data
        if data and "iss" in data:
            return {
                "footprint_km": round(data["iss"].get("footprint", 0), 2),
            }
        return {}
