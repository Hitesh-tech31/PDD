from __future__ import annotations

DEVICE_TYPES = (
    "power_bank",
    "wall_adapter",
    "laptop_charger",
    "wireless_magsafe",
    "venue_station",
)

CONNECTOR_TYPES = (
    "usb_c",
    "lightning",
    "micro_usb",
    "usb_a",
    "wireless_qi",
    "laptop_usb_c_pd",
)

SHARING_TYPES = ("free", "deposit", "paid")

CHARGER_STATUSES = ("available", "in_use", "offline")

REQUEST_STATUSES = (
    "pending",
    "approved",
    "active",
    "completed",
    "declined",
    "cancelled",
)

VENUE_TYPES = ("individual", "cafe", "library", "shop", "campus")

REVIEW_TAGS = (
    "Fast Charging",
    "Punctual",
    "Friendly",
    "Safe Location",
    "Accurate Listing",
)

# Max wrong PIN attempts before requiring lender/borrower intervention
MAX_PIN_ATTEMPTS = 5

# Average power delivery utilization factor for kWh impact estimate
ENERGY_UTILIZATION_FACTOR = 0.65
