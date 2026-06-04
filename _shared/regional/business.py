"""Regional business configuration — order channels, expense categories.

Lightweight key-value config per region. No ABC needed — these are data,
not behavior.
"""

ORDER_CHANNELS: dict[str, list[str]] = {
    "CN": ["门店", "美团", "饿了吗", "抖音", "微信", "大众点评", "小红书"],
    "US": ["In-store", "Online", "DoorDash", "Uber Eats", "Grubhub", "Toast", "Square"],
    "XX": ["In-store", "Online", "Delivery Partner", "Social Media", "Phone Order"],
}

EXPENSE_CATEGORIES: dict[str, list[str]] = {
    "CN": ["原料采购", "房租", "水电", "工资", "设备维护", "包装", "物流", "营销推广", "平台佣金", "税费"],
    "US": ["Inventory & Supplies", "Rent", "Utilities", "Payroll", "Equipment", "Packaging", "Shipping", "Marketing", "Platform Fees", "Taxes & Licenses"],
    "XX": ["Supplies", "Rent", "Utilities", "Payroll", "Equipment", "Packaging", "Shipping", "Marketing", "Fees", "Taxes"],
}


def get_order_channels(region_code: str = "XX") -> list[str]:
    """Get order channel names for a region."""
    return ORDER_CHANNELS.get(region_code, ORDER_CHANNELS["XX"])


def get_expense_categories(region_code: str = "XX") -> list[str]:
    """Get expense category names for a region."""
    return EXPENSE_CATEGORIES.get(region_code, EXPENSE_CATEGORIES["XX"])
