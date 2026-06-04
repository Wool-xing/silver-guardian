"""Multi-currency support — exchange rates, conversion, formatting.

Production should use a live exchange rate API (e.g., exchangerate-api.com).
These are static reference rates for demo/development.
"""
from decimal import Decimal, ROUND_HALF_UP
from typing import Literal

CurrencyCode = Literal["CNY", "USD", "EUR", "GBP", "JPY", "KRW", "SGD", "AUD", "CAD", "HKD", "TWD", "INR", "BRL", "MXN", "AED", "THB", "VND", "IDR", "MYR", "PHP"]

SUPPORTED_CURRENCIES: list[CurrencyCode] = [
    "CNY", "USD", "EUR", "GBP", "JPY", "KRW", "SGD", "AUD", "CAD", "HKD",
]

CURRENCY_SYMBOLS: dict[CurrencyCode, str] = {
    "CNY": "¥",
    "USD": "$",
    "EUR": "€",
    "GBP": "£",
    "JPY": "¥",
    "KRW": "₩",
    "SGD": "S$",
    "AUD": "A$",
    "CAD": "C$",
    "HKD": "HK$",
    "TWD": "NT$",
    "INR": "₹",
    "BRL": "R$",
    "MXN": "Mex$",
    "AED": "AED",
    "THB": "฿",
    "VND": "₫",
    "IDR": "Rp",
    "MYR": "RM",
    "PHP": "₱",
}

CURRENCY_NAMES: dict[CurrencyCode, dict[str, str]] = {
    "CNY": {"en": "Chinese Yuan", "zh": "人民币"},
    "USD": {"en": "US Dollar", "zh": "美元"},
    "EUR": {"en": "Euro", "zh": "欧元"},
    "GBP": {"en": "British Pound", "zh": "英镑"},
    "JPY": {"en": "Japanese Yen", "zh": "日元"},
    "KRW": {"en": "Korean Won", "zh": "韩元"},
    "SGD": {"en": "Singapore Dollar", "zh": "新加坡元"},
    "AUD": {"en": "Australian Dollar", "zh": "澳元"},
    "CAD": {"en": "Canadian Dollar", "zh": "加元"},
    "HKD": {"en": "Hong Kong Dollar", "zh": "港元"},
}

# Reference rates (base: USD = 1.0). Update for production.
EXCHANGE_RATES: dict[CurrencyCode, Decimal] = {
    "USD": Decimal("1.0"),
    "CNY": Decimal("7.25"),
    "EUR": Decimal("0.92"),
    "GBP": Decimal("0.79"),
    "JPY": Decimal("155.0"),
    "KRW": Decimal("1370.0"),
    "SGD": Decimal("1.35"),
    "AUD": Decimal("1.53"),
    "CAD": Decimal("1.37"),
    "HKD": Decimal("7.82"),
    "TWD": Decimal("32.5"),
    "INR": Decimal("83.5"),
    "BRL": Decimal("5.15"),
    "MXN": Decimal("17.2"),
    "AED": Decimal("3.67"),
    "THB": Decimal("36.5"),
    "VND": Decimal("25400"),
    "IDR": Decimal("16200"),
    "MYR": Decimal("4.72"),
    "PHP": Decimal("57.5"),
}


def convert(amount: float | Decimal, from_currency: str, to_currency: str) -> Decimal:
    """Convert amount between currencies using USD as intermediate."""
    if from_currency == to_currency:
        return Decimal(str(amount))
    amount_usd = Decimal(str(amount)) / EXCHANGE_RATES.get(from_currency, Decimal("1"))
    return (amount_usd * EXCHANGE_RATES.get(to_currency, Decimal("1"))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def format_amount(amount: float | Decimal, currency: str, locale: str = "en") -> str:
    """Format amount with currency symbol."""
    symbol = CURRENCY_SYMBOLS.get(currency, currency)
    d = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if currency in ("JPY", "KRW", "VND", "IDR"):
        d = Decimal(str(amount)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    if locale == "zh":
        return f"{symbol}{d}"
    return f"{symbol}{d}"


def get_user_currencies():
    """Return list of currency options for API."""
    return [
        {"code": c, "symbol": CURRENCY_SYMBOLS.get(c, c), "name": CURRENCY_NAMES.get(c, {}).get("en", c)}
        for c in SUPPORTED_CURRENCIES
    ]
