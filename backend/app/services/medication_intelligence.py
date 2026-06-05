"""Medication intelligence — drug interaction warnings, adherence scoring, refill prediction.

Identifies known drug-drug interactions, calculates medication adherence rates,
and predicts when refills are needed.
"""

from datetime import date, datetime, timezone, timedelta
from collections import defaultdict
import logging

logger = logging.getLogger("silver-guardian")

# Known drug-drug interactions (drug pairs that should not be combined)
# Format: frozenset({drug_a_lower, drug_b_lower}) -> warning
DRUG_INTERACTIONS = {
    frozenset({"华法林", "阿司匹林"}): "⚠️ 华法林+阿司匹林：增加出血风险，需监测INR",
    frozenset({"华法林", "布洛芬"}): "⚠️ 华法林+布洛芬：增加消化道出血风险",
    frozenset({"降压药", "布洛芬"}): "⚠️ 降压药+布洛芬：布洛芬可能降低降压效果",
    frozenset({"硝苯地平", "葡萄柚"}): "⚠️ 硝苯地平+葡萄柚：葡萄柚增加药物血浓度，可能引起低血压",
    frozenset({"阿托伐他汀", "葡萄柚"}): "⚠️ 阿托伐他汀+葡萄柚：增加横纹肌溶解风险",
    frozenset({"二甲双胍", "碘造影剂"}): "⚠️ 二甲双胍+碘造影剂：增加乳酸酸中毒风险，检查前需停用48h",
    frozenset({"ACEI", "保钾利尿剂"}): "⚠️ ACEI+保钾利尿剂：高钾血症风险",
    frozenset({"地高辛", "胺碘酮"}): "⚠️ 地高辛+胺碘酮：增加地高辛中毒风险",
    frozenset({"他汀类", "大环内酯类抗生素"}): "⚠️ 他汀+大环内酯类抗生素：增加横纹肌溶解风险",
}


# Drug name mapping for fuzzy matching
DRUG_ALIASES = {
    "阿司匹林": ["aspirin", "拜阿司匹林", "阿司匹林肠溶片"],
    "华法林": ["warfarin", "华法林钠"],
    "硝苯地平": ["nifedipine", "心痛定", "硝苯地平缓释片", "硝苯地平控释片", "络活喜"],
    "布洛芬": ["ibuprofen", "芬必得", "布洛芬缓释胶囊"],
    "二甲双胍": ["metformin", "格华止"],
    "阿托伐他汀": ["atorvastatin", "立普妥", "阿乐"],
    "地高辛": ["digoxin"],
    "胺碘酮": ["amiodarone"],
}


def check_interactions(drug_names: list[str]) -> list[dict]:
    """Check for drug-drug interactions among a list of medications."""
    warnings = []
    normalized = [_normalize_drug_name(name) for name in drug_names]

    for i in range(len(normalized)):
        for j in range(i + 1, len(normalized)):
            pair = frozenset({normalized[i].lower(), normalized[j].lower()})
            for known_pair, warning in DRUG_INTERACTIONS.items():
                # Check if the normalized names match any in the known pair
                pair_lower = {p.lower() for p in known_pair}
                our_lower = {normalized[i].lower(), normalized[j].lower()}
                if our_lower & pair_lower == pair_lower or any(
                    any(alias.lower() in n.lower() for alias in _get_aliases(known_drug))
                    for known_drug in known_pair
                    for n in our_lower
                ):
                    # Use simpler check: if both drugs match known pair
                    pass

            # Simpler approach: direct match
            if pair in DRUG_INTERACTIONS:
                warnings.append({
                    "drugs": [drug_names[i], drug_names[j]],
                    "severity": "high",
                    "warning": DRUG_INTERACTIONS[pair],
                })
            else:
                # Check alias matches
                for known_pair, warning in DRUG_INTERACTIONS.items():
                    known_list = list(known_pair)
                    if (_drug_matches(drug_names[i], known_list[0]) and _drug_matches(drug_names[j], known_list[1])) or \
                       (_drug_matches(drug_names[i], known_list[1]) and _drug_matches(drug_names[j], known_list[0])):
                        warnings.append({
                            "drugs": [drug_names[i], drug_names[j]],
                            "severity": "high",
                            "warning": warning,
                        })
                        break

    return warnings


def calculate_adherence(medication: dict, logs: list[dict]) -> dict:
    """Calculate medication adherence rate.

    medication: {id, drug_name, frequency, reminder_times, start_date}
    logs: [{taken_at, confirmed_by}, ...]
    """
    frequency = medication.get("frequency", "daily")
    doses_per_day = {"daily": 1, "twice_daily": 2, "three_times_daily": 3, "weekly": 1/7}.get(frequency, 1)
    reminder_times = medication.get("reminder_times", [])

    today = date.today()
    start = medication.get("start_date")
    if isinstance(start, str):
        start = date.fromisoformat(start)

    if not start:
        return {"adherence_rate": 0, "status": "unknown", "missed_doses": 0, "total_doses": 0}

    days_active = max(1, (today - start).days + 1)
    expected_doses = int(days_active * doses_per_day)
    actual_doses = len(logs)

    # Recent adherence (last 7 days)
    week_ago = datetime.now(timezone.utc) - timedelta(days=7)
    recent_logs = [l for l in logs if _parse_log_time(l.get("taken_at", "")) >= week_ago]
    recent_expected = int(min(7, days_active) * doses_per_day)
    recent_actual = len(recent_logs)

    adherence = round(actual_doses / expected_doses * 100, 1) if expected_doses > 0 else 0
    recent_adherence = round(recent_actual / recent_expected * 100, 1) if recent_expected > 0 else 0

    status = "good" if adherence >= 80 else "warning" if adherence >= 50 else "danger"

    return {
        "adherence_rate": adherence,
        "recent_adherence_rate": recent_adherence,
        "status": status,
        "missed_doses": expected_doses - actual_doses,
        "total_doses": expected_doses,
        "days_tracked": days_active,
    }


def predict_refill(medication: dict, adherence: dict) -> dict:
    """Predict when medication needs refill."""
    dosage = medication.get("dosage", "")
    frequency = medication.get("frequency", "daily")

    # Simple estimation: assume 30-day supply for daily meds
    doses_per_day = {"daily": 1, "twice_daily": 2, "three_times_daily": 3, "weekly": 1/7}.get(frequency, 1)

    # Estimate pills remaining based on prescription date and adherence
    start_date = medication.get("start_date")
    if isinstance(start_date, str):
        start_date = date.fromisoformat(start_date)

    if not start_date:
        return {"days_remaining": None, "refill_date": None, "urgent": False}

    days_elapsed = max(1, (date.today() - start_date).days)
    pills_used = int(days_elapsed * doses_per_day * (adherence.get("adherence_rate", 100) / 100))

    # Assume 90-day prescription
    pills_total = int(90 * doses_per_day)
    pills_remaining = max(0, pills_total - pills_used)
    days_remaining = int(pills_remaining / doses_per_day) if doses_per_day > 0 else 0

    if days_remaining <= 7:
        refill_date = date.today()
        urgent = True
    elif days_remaining <= 14:
        refill_date = date.today() + timedelta(days=days_remaining - 7)
        urgent = False
    else:
        refill_date = date.today() + timedelta(days=days_remaining - 7)
        urgent = False

    return {
        "days_remaining": days_remaining,
        "refill_date": str(refill_date),
        "urgent": urgent,
        "estimated_pills_remaining": pills_remaining,
    }


def _normalize_drug_name(name: str) -> str:
    """Normalize drug name for matching."""
    for standard, aliases in DRUG_ALIASES.items():
        if name.lower() in [a.lower() for a in aliases] or standard.lower() in name.lower():
            return standard
    return name


def _get_aliases(drug: str) -> list[str]:
    """Get all aliases for a drug."""
    return DRUG_ALIASES.get(drug, [drug])


def _drug_matches(name: str, target: str) -> bool:
    """Check if drug name matches target (including aliases)."""
    name_lower = name.lower()
    target_lower = target.lower()
    if target_lower in name_lower or name_lower in target_lower:
        return True
    for alias in _get_aliases(target):
        if alias.lower() in name_lower:
            return True
    return False


def _parse_log_time(taken_at) -> datetime:
    """Parse medication log timestamp."""
    if isinstance(taken_at, datetime):
        if taken_at.tzinfo is None:
            return taken_at.replace(tzinfo=timezone.utc)
        return taken_at
    if isinstance(taken_at, str):
        try:
            dt = datetime.fromisoformat(taken_at)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except Exception:
            pass
    return datetime.min.replace(tzinfo=timezone.utc)
