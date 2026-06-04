"""Regional tax estimation engines.

TaxEngine ABC → estimate_tax(income_records, tax_year) → dict
"""
from abc import ABC, abstractmethod
from datetime import date
from collections import defaultdict


class TaxEngine(ABC):
    """Abstract tax estimation engine. Subclass per tax jurisdiction."""

    @abstractmethod
    def estimate_tax(self, income_records: list[dict], tax_year: int | None = None) -> dict:
        """Estimate annual tax. Returns dict with tax_year, total_income, estimated_tax, etc."""
        ...

    @abstractmethod
    def get_region_code(self) -> str:
        """Two-letter region code this engine covers."""
        ...


class ChinaTaxEngine(TaxEngine):
    """Chinese individual income tax — progressive 3%-45% brackets.

    Covers: 劳务报酬 + 经营所得 for freelancers.
    Standard deduction: 60,000 CNY/year.
    """

    def get_region_code(self) -> str:
        return "CN"

    def estimate_tax(self, income_records: list[dict], tax_year: int | None = None) -> dict:
        if tax_year is None:
            tax_year = date.today().year

        yearly = [r for r in income_records if str(r.get("transaction_at", ""))[:4] == str(tax_year)]
        total_income = sum(r.get("amount", 0) for r in yearly)

        if total_income == 0:
            return {
                "tax_year": tax_year, "total_income": 0, "estimated_tax": 0,
                "effective_rate": 0, "threshold_used": 60000, "deductions": [], "breakdown": [],
            }

        standard_deduction = 60000
        social_insurance = min(total_income * 0.08, 24000)
        taxable = max(0, total_income - standard_deduction - social_insurance)

        brackets = [
            (36000, 0.03, 0),
            (144000, 0.10, 2520),
            (300000, 0.20, 16920),
            (420000, 0.25, 31920),
            (660000, 0.30, 52920),
            (960000, 0.35, 85920),
            (float("inf"), 0.45, 181920),
        ]
        bracket_label = "3%"
        tax = 0
        for threshold, rate, quick_deduction in brackets:
            if taxable <= threshold:
                tax = taxable * rate - quick_deduction
                bracket_label = f"{int(rate * 100)}%"
                break
        tax = max(0, tax)

        quarterly = defaultdict(float)
        for r in yearly:
            month = int(str(r.get("transaction_at", ""))[5:7])
            quarterly[f"Q{(month - 1) // 3 + 1}"] += r.get("amount", 0)

        return {
            "tax_year": tax_year,
            "total_income": round(total_income, 2),
            "taxable_income": round(taxable, 2),
            "estimated_tax": round(tax, 2),
            "effective_rate": round(tax / total_income * 100, 1) if total_income > 0 else 0,
            "tax_bracket": bracket_label,
            "standard_deduction": standard_deduction,
            "social_insurance_deduction": round(social_insurance, 2),
            "threshold_used": 60000,
            "quarterly_income": dict(quarterly),
            "deductions": [
                {"name": "Basic deduction", "amount": standard_deduction},
                {"name": "Social insurance (estimated)", "amount": round(social_insurance, 2)},
            ],
            "ai_tips": _cn_tax_tips(total_income, taxable, tax),
        }


class USTaxEngine(TaxEngine):
    """US self-employment + federal income tax (simplified).

    Self-employment tax: 15.3% (SS 12.4% + Medicare 2.9%) on 92.35% of net earnings.
    Federal brackets: 10%, 12%, 22%, 24%, 32%, 35%, 37%.
    Standard deduction: $14,600 (single, 2024).
    """

    def get_region_code(self) -> str:
        return "US"

    def estimate_tax(self, income_records: list[dict], tax_year: int | None = None) -> dict:
        if tax_year is None:
            tax_year = date.today().year

        yearly = [r for r in income_records if str(r.get("transaction_at", ""))[:4] == str(tax_year)]
        total_income = sum(r.get("amount", 0) for r in yearly)

        if total_income == 0:
            return {
                "tax_year": tax_year, "total_income": 0, "estimated_tax": 0,
                "effective_rate": 0, "threshold_used": 14600, "deductions": [], "breakdown": [],
            }

        standard_deduction = 14600
        # Self-employment tax on 92.35% of net earnings
        se_taxable = total_income * 0.9235
        se_tax = se_taxable * 0.153

        # Income tax: SE deduction (half of SE tax) reduces taxable
        se_deduction = se_tax / 2
        taxable_income = max(0, total_income - standard_deduction - se_deduction)

        brackets = [
            (11600, 0.10, 0),
            (47150, 0.12, 1160),
            (100525, 0.22, 5486),
            (191950, 0.24, 17237),
            (243725, 0.32, 32620),
            (609350, 0.35, 49173),
            (float("inf"), 0.37, 177114),
        ]
        bracket_label = "10%"
        income_tax = 0
        for threshold, rate, base in brackets:
            if taxable_income <= threshold:
                income_tax = taxable_income * rate - base if rate > 0.10 else taxable_income * rate
                bracket_label = f"{int(rate * 100)}%"
                break
        income_tax = max(0, income_tax)
        total_tax = se_tax + income_tax

        return {
            "tax_year": tax_year,
            "total_income": round(total_income, 2),
            "taxable_income": round(taxable_income, 2),
            "estimated_tax": round(total_tax, 2),
            "effective_rate": round(total_tax / total_income * 100, 1) if total_income > 0 else 0,
            "tax_bracket": bracket_label,
            "breakdown": {
                "self_employment_tax": round(se_tax, 2),
                "income_tax": round(income_tax, 2),
            },
            "standard_deduction": standard_deduction,
            "deductions": [
                {"name": "Standard deduction", "amount": standard_deduction},
                {"name": "SE tax deduction", "amount": round(se_deduction, 2)},
            ],
            "ai_tips": _us_tax_tips(total_income, total_tax),
        }


class DefaultTaxEngine(TaxEngine):
    """Simple flat-rate estimator for regions without specific rules.

    Uses 20% flat rate with basic deduction (~10,000 USD equivalent).
    """

    def get_region_code(self) -> str:
        return "XX"

    def estimate_tax(self, income_records: list[dict], tax_year: int | None = None) -> dict:
        if tax_year is None:
            tax_year = date.today().year

        yearly = [r for r in income_records if str(r.get("transaction_at", ""))[:4] == str(tax_year)]
        total_income = sum(r.get("amount", 0) for r in yearly)

        if total_income == 0:
            return {
                "tax_year": tax_year, "total_income": 0, "estimated_tax": 0,
                "effective_rate": 0, "threshold_used": 10000, "deductions": [], "breakdown": [],
            }

        deduction = 10000
        taxable = max(0, total_income - deduction)
        tax = taxable * 0.20

        return {
            "tax_year": tax_year,
            "total_income": round(total_income, 2),
            "taxable_income": round(taxable, 2),
            "estimated_tax": round(tax, 2),
            "effective_rate": round(tax / total_income * 100, 1) if total_income > 0 else 0,
            "tax_bracket": "20% flat",
            "standard_deduction": deduction,
            "threshold_used": deduction,
            "deductions": [{"name": "Standard deduction", "amount": deduction}],
            "ai_tips": ["Consider consulting a local tax professional for region-specific advice."],
        }


def _cn_tax_tips(total: float, taxable: float, tax: float) -> list[str]:
    tips = []
    if taxable > 144000:
        tips.append(f"Annual taxable income ¥{taxable:,.0f} — in higher bracket. Maximize special deductions: housing rent/mortgage interest, children's education, continuing education, major medical, elderly support.")
        tips.append("Consider registering as sole proprietor — business income uses 5-level progressive rate (5%-35%), potentially lower than comprehensive income rate.")
    if total > 0:
        tips.append("Keep all business-related invoices (equipment/software/travel/office) for cost deduction.")
        tips.append("Complete annual tax settlement March-June each year.")
        tips.append("Personal pension account contribution up to ¥12,000/year is fully pre-tax deductible.")
    if taxable <= 36000 and tax > 0:
        tips.append("Currently in lowest bracket (3%). File for refund if you have additional deductions.")
    return tips


def _us_tax_tips(total: float, total_tax: float) -> list[str]:
    tips = []
    if total > 50000:
        tips.append("Consider forming an LLC or S-Corp — may reduce self-employment tax burden.")
        tips.append("Max out SEP IRA or Solo 401(k) contributions to reduce taxable income.")
    if total > 0:
        tips.append("Track all business expenses: home office, equipment, software, internet, travel.")
        tips.append("Make quarterly estimated tax payments to avoid underpayment penalties.")
        tips.append("File Schedule C with Form 1040 by April 15.")
    return tips


# Engine registry
_ENGINES: dict[str, TaxEngine] = {
    "CN": ChinaTaxEngine(),
    "US": USTaxEngine(),
    "XX": DefaultTaxEngine(),
}


def get_tax_engine(region_code: str = "XX") -> TaxEngine:
    """Get tax engine for region. Falls back to DefaultTaxEngine."""
    return _ENGINES.get(region_code, _ENGINES["XX"])
