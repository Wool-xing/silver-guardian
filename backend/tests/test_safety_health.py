"""silver-guardian safety + health service tests — haversine, vital trends, activity baseline."""
import pytest
from datetime import date, datetime, timezone, timedelta


# ============================================================
# Haversine distance calculation
# ============================================================

def _haversine(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Calculate distance between two points in meters."""
    from math import radians, sin, cos, sqrt, asin
    R = 6371000
    dlat = radians(lat2 - lat1)
    dlng = radians(lng2 - lng1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlng / 2) ** 2
    return R * 2 * asin(sqrt(a))


class TestHaversine:
    def test_same_point_returns_zero(self):
        assert _haversine(39.9, 116.4, 39.9, 116.4) == 0.0

    def test_known_distance_beijing(self):
        # 天安门 → 故宫北门 ≈ 1km
        d = _haversine(39.9042, 116.3974, 39.9163, 116.3972)
        assert 1000 < d < 1500

    def test_shanghai_nanjing(self):
        # 上海 → 南京 ≈ 270km
        d = _haversine(31.2304, 121.4737, 32.0603, 118.7969)
        assert 260000 < d < 280000

    def test_within_500m_radius(self):
        # Points ~200m apart
        d = _haversine(39.9042, 116.3974, 39.9050, 116.3990)
        assert d < 500


# ============================================================
# Activity analyzer — baseline learning + deviation detection
# ============================================================

from app.services.activity_analyzer import learn_baseline, detect_deviations


def _make_log(record_type: str, steps: int = 0, location_name: str = "", day: str = "2026-06-06"):
    log = {
        "record_type": record_type,
        "data": {},
        "recorded_at": f"{day}T10:00:00",
    }
    if record_type == "steps":
        log["data"]["steps"] = steps
    if record_type == "location":
        log["data"]["name"] = location_name
    return log


class TestLearnBaseline:
    @pytest.mark.anyio
    async def test_empty_logs(self):
        result = await learn_baseline([])
        assert result["avg_steps"] == 0
        assert result["days_analyzed"] == 0

    @pytest.mark.anyio
    async def test_single_day(self):
        logs = [
            _make_log("steps", 5000),
            _make_log("steps", 3000),
            _make_log("location", location_name="家"),
            _make_log("call"),
        ]
        result = await learn_baseline(logs)
        assert result["avg_steps"] == 8000
        assert result["avg_locations"] == 1.0
        assert result["avg_calls"] == 1.0
        assert result["days_analyzed"] == 1

    @pytest.mark.anyio
    async def test_multiple_days(self):
        logs = [
            _make_log("steps", 4000, day="2026-06-01"),
            _make_log("location", location_name="家", day="2026-06-01"),
            _make_log("steps", 6000, day="2026-06-02"),
            _make_log("location", location_name="医院", day="2026-06-02"),
            _make_log("steps", 5000, day="2026-06-03"),
        ]
        result = await learn_baseline(logs)
        assert result["avg_steps"] == 5000
        assert result["days_analyzed"] == 3

    @pytest.mark.anyio
    async def test_no_steps_records(self):
        logs = [
            _make_log("location", location_name="家", day="2026-06-01"),
            _make_log("call", day="2026-06-01"),
        ]
        result = await learn_baseline(logs)
        assert result["avg_steps"] == 0
        assert result["avg_locations"] == 1.0


class TestDetectDeviations:
    @pytest.mark.anyio
    async def test_no_deviation_when_normal(self):
        today = [_make_log("steps", 5000)]
        baseline = {"avg_steps": 5000, "steps_stdev": 500}
        deviations = await detect_deviations(today, baseline)
        assert len(deviations) == 0

    @pytest.mark.anyio
    async def test_crash_detected(self):
        today = [_make_log("steps", 200)]
        baseline = {"avg_steps": 5000, "steps_stdev": 1000}
        deviations = await detect_deviations(today, baseline)
        assert len(deviations) == 1
        assert deviations[0]["type"] == "steps_crash"
        assert deviations[0]["severity"] == "high"

    @pytest.mark.anyio
    async def test_drop_detected(self):
        today = [_make_log("steps", 3000)]
        baseline = {"avg_steps": 5000, "steps_stdev": 1000}
        deviations = await detect_deviations(today, baseline)
        assert len(deviations) == 1
        assert deviations[0]["type"] == "steps_drop"
        assert deviations[0]["severity"] == "medium"

    @pytest.mark.anyio
    async def test_no_deviation_with_zero_stdev(self):
        today = [_make_log("steps", 100)]
        baseline = {"avg_steps": 5000, "steps_stdev": 0}
        deviations = await detect_deviations(today, baseline)
        assert len(deviations) == 0


# ============================================================
# Health vitals trend analysis
# ============================================================

from app.api.health import _analyze_vital_trend


class TestVitalTrends:
    def test_no_data(self):
        result = _analyze_vital_trend("blood_pressure", [])
        assert result["status"] == "no_data"

    def test_blood_pressure_high(self):
        result = _analyze_vital_trend("blood_pressure", [{"value": "150/95", "unit": "mmHg", "date": "2026-06-06"}])
        assert result["status"] == "high"
        assert result["severity"] == "warning"

    def test_blood_pressure_elevated(self):
        result = _analyze_vital_trend("blood_pressure", [{"value": "135/85", "unit": "mmHg", "date": "2026-06-06"}])
        assert result["status"] == "elevated"

    def test_blood_pressure_normal(self):
        result = _analyze_vital_trend("blood_pressure", [{"value": "120/80", "unit": "mmHg", "date": "2026-06-06"}])
        assert result["status"] == "normal"

    def test_blood_pressure_low(self):
        result = _analyze_vital_trend("blood_pressure", [{"value": "85/55", "unit": "mmHg", "date": "2026-06-06"}])
        assert result["status"] == "low"

    def test_blood_pressure_invalid(self):
        result = _analyze_vital_trend("blood_pressure", [{"value": "abc", "unit": "mmHg", "date": "2026-06-06"}])
        assert result["status"] == "unknown"

    def test_blood_sugar_very_high(self):
        result = _analyze_vital_trend("blood_sugar", [{"value": "12.0", "unit": "mmol/L", "date": "2026-06-06"}])
        assert result["status"] == "very_high"
        assert result["severity"] == "critical"

    def test_blood_sugar_high(self):
        result = _analyze_vital_trend("blood_sugar", [{"value": "7.5", "unit": "mmol/L", "date": "2026-06-06"}])
        assert result["status"] == "high"

    def test_blood_sugar_low(self):
        result = _analyze_vital_trend("blood_sugar", [{"value": "3.5", "unit": "mmol/L", "date": "2026-06-06"}])
        assert result["status"] == "low"

    def test_blood_sugar_normal(self):
        result = _analyze_vital_trend("blood_sugar", [{"value": "5.5", "unit": "mmol/L", "date": "2026-06-06"}])
        assert result["status"] == "normal"

    def test_weight_change_detected(self):
        records = [
            {"value": "70", "unit": "kg", "date": "2026-05-01"},
            {"value": "72", "unit": "kg", "date": "2026-05-15"},
            {"value": "74", "unit": "kg", "date": "2026-06-01"},
        ]
        result = _analyze_vital_trend("weight", records)
        assert result["status"] == "change"
        assert result["change_kg"] == 4.0

    def test_weight_stable(self):
        records = [{"value": "70", "unit": "kg", "date": "2026-06-01"}]
        result = _analyze_vital_trend("weight", [records[0]])
        assert result["status"] == "stable"

    def test_unknown_vital_type(self):
        result = _analyze_vital_trend("unknown_type", [{"value": "10", "unit": "", "date": "2026-06-06"}])
        assert result["status"] == "recorded"


# ============================================================
# Medication intelligence — adherence + refill + alias matching
# ============================================================

from app.services.medication_intelligence import (
    calculate_adherence,
    predict_refill,
    check_interactions,
    _drug_matches,
)


class TestCalculateAdherence:
    def test_perfect_adherence(self):
        # Use today-based start date so days_active matches log count
        today = date.today()
        start = today - timedelta(days=4)  # 5-day window including today
        med = {"frequency": "daily", "start_date": str(start)}
        logs = [
            {"taken_at": str(start + timedelta(days=i)) + "T08:00:00"}
            for i in range(5)  # 5 doses for 5 days = 100%
        ]
        result = calculate_adherence(med, logs)
        assert result["adherence_rate"] == 100.0
        assert result["status"] == "good"

    def test_no_start_date(self):
        med = {"frequency": "daily"}
        logs = [{"taken_at": "2026-06-01T08:00:00"}]
        result = calculate_adherence(med, logs)
        assert result["adherence_rate"] == 0
        assert result["status"] == "unknown"

    def test_warning_adherence(self):
        today = date.today()
        start = today - timedelta(days=5)  # 6 days
        med = {"frequency": "daily", "start_date": str(start)}
        logs = [{"taken_at": str(start) + "T08:00:00"}]  # 1 out of 6
        result = calculate_adherence(med, logs)
        assert result["status"] == "danger"

    def test_twice_daily_dosing(self):
        today = date.today()
        start = today - timedelta(days=2)  # 3 days
        med = {"frequency": "twice_daily", "start_date": str(start)}
        logs = [
            {"taken_at": str(start) + "T08:00:00"},
            {"taken_at": str(start) + "T20:00:00"},
            {"taken_at": str(today) + "T08:00:00"},
        ]
        result = calculate_adherence(med, logs)
        assert result["total_doses"] == 6  # 3 days * 2 doses
        assert result["missed_doses"] == 3


class TestPredictRefill:
    def test_no_start_date(self):
        result = predict_refill({"frequency": "daily"}, {"adherence_rate": 100})
        assert result["days_remaining"] is None
        assert result["refill_date"] is None

    def test_urgent_refill(self):
        med = {"frequency": "daily", "start_date": str(date.today() - timedelta(days=85))}
        result = predict_refill(med, {"adherence_rate": 100})
        assert result["urgent"] is True

    def test_normal_refill(self):
        med = {"frequency": "daily", "start_date": str(date.today() - timedelta(days=30))}
        result = predict_refill(med, {"adherence_rate": 100})
        assert result["urgent"] is False
        assert result["days_remaining"] > 14

    def test_twice_daily_refill(self):
        med = {"frequency": "twice_daily", "start_date": str(date.today() - timedelta(days=42))}
        result = predict_refill(med, {"adherence_rate": 100})
        # 90*2=180 total pills, 42*2=84 used, 96 remaining / 2 per day = 48 days
        assert result["days_remaining"] >= 40
        assert result["urgent"] is False


class TestDrugMatching:
    def test_exact_match(self):
        assert _drug_matches("阿司匹林", "阿司匹林") is True

    def test_alias_match(self):
        assert _drug_matches("aspirin", "阿司匹林") is True

    def test_partial_match(self):
        assert _drug_matches("拜阿司匹林", "阿司匹林") is True

    def test_no_match(self):
        assert _drug_matches("维生素C", "阿司匹林") is False


class TestCheckInteractions:
    def test_known_interaction(self):
        warnings = check_interactions(["华法林", "阿司匹林"])
        assert len(warnings) == 1
        assert "出血" in warnings[0]["warning"]

    def test_no_interaction(self):
        warnings = check_interactions(["阿司匹林", "维生素C"])
        assert len(warnings) == 0

    def test_three_drugs(self):
        warnings = check_interactions(["华法林", "阿司匹林", "布洛芬"])
        # 华法林+阿司匹林 and 华法林+布洛芬
        assert len(warnings) >= 1

    def test_single_drug(self):
        warnings = check_interactions(["阿司匹林"])
        assert len(warnings) == 0

    def test_empty_list(self):
        warnings = check_interactions([])
        assert len(warnings) == 0
