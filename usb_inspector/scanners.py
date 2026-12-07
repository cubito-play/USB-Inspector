"""USB device and storage-volume inventory."""

import re
from typing import Any

from .windows import run_powershell_json


USB_QUERY = r"""
$ErrorActionPreference = 'Stop'
$items = @(Get-CimInstance -ClassName Win32_PnPEntity |
    Where-Object { $_.PNPDeviceID -like 'USB\*' } |
    Select-Object Name, Manufacturer, PNPClass, Status, PNPDeviceID)
ConvertTo-Json -InputObject $items -Compress
"""

STORAGE_QUERY = r"""
$ErrorActionPreference = 'Stop'
$items = @(Get-CimInstance -ClassName Win32_LogicalDisk |
    Where-Object { $_.DriveType -eq 2 -or $_.DriveType -eq 3 } |
    Select-Object DeviceID, VolumeName, FileSystem, DriveType, Size, FreeSpace)
ConvertTo-Json -InputObject $items -Compress
"""


def scan_usb_devices() -> list[dict[str, Any]]:
    """List USB Plug and Play entries and extract standard VID/PID identifiers."""
    devices = run_powershell_json(USB_QUERY)
    for device in devices:
        instance_id = str(device.get("PNPDeviceID") or "")
        vendor_match = re.search(r"(?:^|&)VID_([0-9A-F]{4})", instance_id, re.I)
        product_match = re.search(r"(?:^|&)PID_([0-9A-F]{4})", instance_id, re.I)
        device["VendorId"] = vendor_match.group(1).upper() if vendor_match else None
        device["ProductId"] = product_match.group(1).upper() if product_match else None
    return devices


def scan_storage() -> list[dict[str, Any]]:
    """List mounted removable and fixed logical disks."""
    return run_powershell_json(STORAGE_QUERY)
