"""Unit tests for activity_analyzer — pure logic."""
import pytest
from app.services.activity_analyzer import analyze_activity


class TestAnalyzeActivity:
    @pytest.mark.anyio
    async def test_empty_logs(self):
        result = await analyze_activity([])
        assert result["total_steps"] == 0
        assert result["has_anomaly"] is False

    @pytest.mark.anyio
    async def test_very_low_steps(self):
        logs = [
            {"record_type": "steps", "data": {"steps": 50}, "recorded_at": "2026-06-01T10:00:00"},
        ]
        result = await analyze_activity(logs)
        assert result["has_anomaly"] is True
        assert any(a["severity"] == "high" for a in result["anomalies"])

    @pytest.mark.anyio
    async def test_normal_activity(self):
        logs = [
            {"record_type": "steps", "data": {"steps": 3000}, "recorded_at": "2026-06-01T10:00:00"},
            {"record_type": "location", "data": {"name": "公园"}, "recorded_at": "2026-06-01T12:00:00"},
            {"record_type": "call", "data": {}, "recorded_at": "2026-06-01T14:00:00"},
        ]
        result = await analyze_activity(logs)
        assert result["total_steps"] == 3000
        assert result["location_count"] == 1
        assert result["activity_score"] >= 80

    @pytest.mark.anyio
    async def test_no_location_data(self):
        logs = [
            {"record_type": "steps", "data": {"steps": 2000}},
        ]
        result = await analyze_activity(logs)
        assert any(a["type"] == "no_location" for a in result["anomalies"])

    @pytest.mark.anyio
    async def test_stayed_home(self):
        logs = [
            {"record_type": "location", "data": {"name": "家"}, "recorded_at": "2026-06-01T08:00:00"},
            {"record_type": "location", "data": {"name": "家"}, "recorded_at": "2026-06-01T18:00:00"},
        ]
        result = await analyze_activity(logs)
        assert any(a["type"] == "stayed_home" for a in result["anomalies"])
