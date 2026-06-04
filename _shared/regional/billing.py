"""Regional bill parsers — pluggable CSV parser per payment ecosystem.

Each region defines column mappings for its popular payment platforms.
"""
import csv
import io
from abc import ABC, abstractmethod
from datetime import datetime


class BillParser(ABC):
    """Abstract bill parser. Subclass per region with localized column mappings."""

    @abstractmethod
    def parse(self, source_type: str, content: str) -> list[dict]:
        """Parse transaction CSV. Returns list of {merchant, amount, date, source, description}."""
        ...

    @abstractmethod
    def get_supported_sources(self) -> list[str]:
        """List supported source_type values for this region."""
        ...

    @abstractmethod
    def get_region_code(self) -> str:
        ...


class _CSVParserBase(BillParser):
    """Shared CSV parsing logic."""

    def _parse_csv(self, content: str, col_map: dict, source: str) -> list[dict]:
        """Parse CSV using column mapping.

        col_map keys: 'amount', 'date', 'merchant', 'description', 'type'
        col_map values: list of possible column names (first match wins)
        """
        reader = csv.DictReader(io.StringIO(content))
        transactions = []

        for row in reader:
            # Amount
            amount = 0.0
            for amt_col in col_map.get("amount", []):
                if amt_col in row:
                    try:
                        amount = abs(float(row[amt_col].replace("¥", "").replace("$", "").replace(",", "").strip()))
                        break
                    except (ValueError, TypeError):
                        continue
            if amount == 0.0:
                continue

            # Skip income if type column exists
            for type_col in col_map.get("type", []):
                if type_col in row and row[type_col] in ("收入", "income", "Income", "credit"):
                    amount = 0.0
                    break
            if amount == 0.0:
                continue

            # Date
            date_str = ""
            for date_col in col_map.get("date", []):
                if date_col in row:
                    date_str = row[date_col]
                    break
            date_parsed = _try_parse_date(date_str)

            # Merchant
            merchant = ""
            for m_col in col_map.get("merchant", []):
                if m_col in row and row[m_col].strip():
                    merchant = row[m_col].strip()
                    break

            # Description
            description = ""
            for d_col in col_map.get("description", []):
                if d_col in row and row[d_col].strip():
                    description = row[d_col].strip()
                    break

            transactions.append({
                "merchant": merchant,
                "amount": amount,
                "date": date_parsed,
                "source": source,
                "description": description,
            })
        return transactions


# ── China column mappings ─────────────────────────────────────────

CN_COLUMN_MAPS = {
    "alipay": {
        "amount": ["金额", "amount"],
        "date": ["交易时间", "date"],
        "merchant": ["交易对方", "merchant"],
        "description": ["商品说明", "description"],
        "type": ["收/支", "type"],
    },
    "wechat": {
        "amount": ["金额(元)", "amount"],
        "date": ["交易时间", "date"],
        "merchant": ["交易对方", "merchant"],
        "description": ["商品", "description"],
        "type": ["收/支", "type"],
    },
    "bank": {
        "amount": ["金额", "交易金额", "amount", "Amount", "交易金额(元)"],
        "date": ["交易日期", "记账日期", "date", "Date", "交易时间"],
        "merchant": ["交易对方", "商户名称", "merchant", "Merchant", "交易摘要", "摘要"],
        "description": ["摘要", "description"],
        "type": [],
    },
}

# ── International column mappings ─────────────────────────────────

INTL_COLUMN_MAPS = {
    "bank": {
        "amount": ["amount", "Amount", "Debit", "debit", "Value"],
        "date": ["date", "Date", "Transaction Date", "Posted Date", "Value Date"],
        "merchant": ["merchant", "Merchant", "Description", "Narrative", "Payee", "Name"],
        "description": ["description", "Description", "Memo", "Reference", "Narrative"],
        "type": ["type", "Type", "Transaction Type"],
    },
    "paypal": {
        "amount": ["Gross", "Amount", "Net"],
        "date": ["Date", "Time"],
        "merchant": ["Name", "Counterparty", "Item Title"],
        "description": ["Type", "Subject", "Note"],
        "type": ["Type"],
    },
    "venmo": {
        "amount": ["Amount (total)", "Amount"],
        "date": ["Datetime", "Date"],
        "merchant": ["Payee", "Payer", "From", "To"],
        "description": ["Note", "Description"],
        "type": ["Type", "Payment Type"],
    },
}


class ChinaBillParser(_CSVParserBase):
    """Alipay, WeChat Pay, and Chinese bank CSV parsing."""

    def get_region_code(self) -> str:
        return "CN"

    def get_supported_sources(self) -> list[str]:
        return list(CN_COLUMN_MAPS.keys())

    def parse(self, source_type: str, content: str) -> list[dict]:
        col_map = CN_COLUMN_MAPS.get(source_type)
        if not col_map:
            raise ValueError(f"Unsupported source type for CN: {source_type}")
        return self._parse_csv(content, col_map, source_type)


class DefaultBillParser(_CSVParserBase):
    """International bank + PayPal + Venmo CSV parsing."""

    def get_region_code(self) -> str:
        return "XX"

    def get_supported_sources(self) -> list[str]:
        return list(INTL_COLUMN_MAPS.keys())

    def parse(self, source_type: str, content: str) -> list[dict]:
        col_map = INTL_COLUMN_MAPS.get(source_type)
        if not col_map:
            # Fall back to CN mappings for unknown types
            col_map = CN_COLUMN_MAPS.get(source_type)
        if not col_map:
            raise ValueError(f"Unsupported source type: {source_type}")
        return self._parse_csv(content, col_map, source_type)


def _try_parse_date(date_str: str) -> str:
    if not date_str:
        return ""
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y/%m/%d", "%Y%m%d",
                "%m/%d/%Y", "%m/%d/%Y %H:%M:%S", "%d/%m/%Y", "%d-%m-%Y",
                "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%SZ"):
        try:
            return datetime.strptime(date_str.strip(), fmt).date().isoformat()
        except ValueError:
            continue
    return date_str


_PARSERS: dict[str, BillParser] = {
    "CN": ChinaBillParser(),
    "XX": DefaultBillParser(),
}


def get_bill_parser(region_code: str = "XX") -> BillParser:
    return _PARSERS.get(region_code, _PARSERS["XX"])
