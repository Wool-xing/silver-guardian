"""Regional abstraction layer — pluggable region-specific logic.

Each engine has an abstract base class and concrete implementations.
Factory functions select the right engine based on user region code.

Region codes: "CN" (China), "US" (United States), "XX" (default/international).
"""

from .tax import TaxEngine, ChinaTaxEngine, USTaxEngine, DefaultTaxEngine, get_tax_engine
from .fraud import FraudDetector, ChinaFraudDetector, DefaultFraudDetector, get_fraud_detector
from .billing import BillParser, ChinaBillParser, DefaultBillParser, get_bill_parser
from .business import get_order_channels, ORDER_CHANNELS
from .seeding import RegionSeeder, ChinaRegionSeeder, DefaultRegionSeeder, get_region_seeder

__all__ = [
    "TaxEngine", "ChinaTaxEngine", "USTaxEngine", "DefaultTaxEngine", "get_tax_engine",
    "FraudDetector", "ChinaFraudDetector", "DefaultFraudDetector", "get_fraud_detector",
    "BillParser", "ChinaBillParser", "DefaultBillParser", "get_bill_parser",
    "get_order_channels", "ORDER_CHANNELS",
    "RegionSeeder", "ChinaRegionSeeder", "DefaultRegionSeeder", "get_region_seeder",
]
