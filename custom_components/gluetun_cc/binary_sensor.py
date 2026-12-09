"""Binary sensors for Gluetun VPN connectivity."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import _entry_settings
from .const import DOMAIN
from .coordinator import GluetunPublicIpCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities
) -> None:
    """Set up the Gluetun connection binary sensor."""
    instance_name, _, _, tunnel_name = _entry_settings(entry)
    display_name = tunnel_name or instance_name
    data = hass.data[DOMAIN][entry.entry_id]
    coordinator: GluetunPublicIpCoordinator = data["public_ip_coordinator"]
    device_info = DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=display_name,
        manufacturer="Gluetun",
        configuration_url=data["base_url"],
    )

    async_add_entities(
        [GluetunConnectedBinarySensor(coordinator, display_name, device_info)]
    )


class GluetunConnectedBinarySensor(
    CoordinatorEntity[GluetunPublicIpCoordinator], BinarySensorEntity
):
    """Report whether Gluetun has been assigned a VPN IP address."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    def __init__(
        self,
        coordinator: GluetunPublicIpCoordinator,
        display_name: str,
        device_info: DeviceInfo,
    ) -> None:
        super().__init__(coordinator)
        self._attr_name = f"Gluetun {display_name} Connected"
        self._attr_unique_id = f"gluetun_{display_name}_connected_binary_sensor"
        self._attr_device_info = device_info

    @property
    def is_on(self) -> bool:
        """Return true when Gluetun reports an assigned public IP address."""
        ip_address = self.coordinator.data.get("public_ip")
        return isinstance(ip_address, str) and bool(ip_address.strip())
