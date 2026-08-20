"""Dropdown suggestions seeded from the real spreadsheets (Init file sheet,
observed Status/Category columns). These are suggestions (via <datalist>),
not hard constraints -- any value can still be typed.
"""

STOCK_STATUS = ["Good", "New", "Out", "Pending Inspection", "Pending to Customer"]
STOCK_CATEGORY = ["Tool", "Paid Part", "Jig", "Consumable"]

REPAIR_STATUS = [
    "PO",
    "Received",
    "Stock",
    "Delivered",
    "Processing",
    "Modifying",
    "Replace",
    "Installed",
    "Done",
    "R&D",
    "Demo kit",
    "Follow up",
    "Closed",
    "Other",
]

REPAIR_CUSTOMERS = [
    "PTW", "GF", "VIS", "SSMC", "UMC", "STM", "GW", "Silterra", "Inger", "Qualcomm",
    "WD", "IFKM", "MMP", "Stock", "AMS", "MMR", "Skywork", "M10N", "M10W", "UTAC",
    "Ryxotech", "STChipPAC", "Siltronic", "JS Tech", "Resonac", "Compitek", "Xfab",
    "MicronTW", "CTF", "I Global Japan", "AMF", "Diodes UK", "FCM GER", "RF360 GER",
]

REPAIR_RESOURCE = ["SI", "NW", "FZ", "HA", "BR", "CH", "SH", "HP"]

REPAIR_LOCATION_SHELF = [
    "Rack 1", "Rack 2", "Rack 3", "Rack 4", "Rack 5",
    "Customer", "JS Tech", "Level 2", "Robot team",
]

COMPONENT_CATEGORIES = ["Resistor", "Capacitor", "Logic IC", "Connector", "Tool/Instrument", "Other"]
