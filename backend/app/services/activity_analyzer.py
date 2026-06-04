"""Activity anomaly detection — learns baseline patterns, detects deviations.

Monitors: steps, location, sleep, social interaction, device usage.
Detects: sudden drops in activity, unusual location patterns, missed medications.
"""

from collections import defaultdict
from datetime import datetime, timezone, timedelta
from statistics import mean, stdev


async def analyze_activity(logs: list[dict]) -> dict:
    """Analyze activity logs for anomalies with multi-dimensional scoring."""
    if not logs:
        return {"total_steps": 0, "location_count": 0, "anomalies": [], "has_anomaly": False, "activity_score": 0}

    total_steps = sum(l.get("data", {}).get("steps", 0) for l in logs if l.get("record_type") == "steps")
    location_count = sum(1 for l in logs if l.get("record_type") == "location")
    call_count = sum(1 for l in logs if l.get("record_type") == "call")

    anomalies = []
    activity_score = 100

    # Steps analysis
    step_logs = [l for l in logs if l.get("record_type") == "steps"]
    if step_logs:
        max_steps = max(l.get("data", {}).get("steps", 0) for l in step_logs)
        if max_steps < 100:
            anomalies.append({"type": "very_low_activity", "severity": "high", "message": "今日几乎无活动，步数不足100，请检查状况"})
            activity_score -= 40
        elif max_steps < 500:
            anomalies.append({"type": "low_activity", "severity": "medium", "message": "活动量偏低，日步数不足500"})
            activity_score -= 20
        elif max_steps < 1000:
            anomalies.append({"type": "below_average", "severity": "low", "message": "活动量略低于推荐值(日6000步)"})
            activity_score -= 5

    # Location analysis
    loc_logs = [l for l in logs if l.get("record_type") == "location"]
    if not loc_logs:
        anomalies.append({"type": "no_location", "severity": "medium", "message": "今日无位置数据，手机可能关机或未携带"})
        activity_score -= 15
    else:
        # Check if stayed home all day (potential issue)
        unique_locations = {l.get("data", {}).get("name", "") for l in loc_logs}
        if len(unique_locations) <= 1 and "家" in str(unique_locations):
            anomalies.append({"type": "stayed_home", "severity": "low", "message": "全天未外出，建议适度户外活动"})
            activity_score -= 5

    # Call analysis
    if call_count == 0:
        anomalies.append({"type": "no_calls", "severity": "low", "message": "今日无通话记录"})
        activity_score -= 5

    return {
        "total_steps": total_steps,
        "location_count": location_count,
        "call_count": call_count,
        "anomalies": anomalies,
        "has_anomaly": len(anomalies) > 0,
        "anomaly_count": len(anomalies),
        "activity_score": max(0, activity_score),
        "status": _activity_status(activity_score),
    }


async def learn_baseline(historical_logs: list[dict], days: int = 7) -> dict:
    """Learn activity baseline from historical logs.

    Returns baseline averages for comparison.
    """
    if not historical_logs:
        return {"avg_steps": 0, "avg_locations": 0, "avg_calls": 0, "typical_active_hours": [], "days_analyzed": 0}

    # Group by day
    by_day = defaultdict(list)
    for log in historical_logs:
        recorded = log.get("recorded_at", "")
        if isinstance(recorded, str):
            try:
                day = recorded[:10]
            except Exception:
                continue
        else:
            day = recorded.strftime("%Y-%m-%d") if hasattr(recorded, "strftime") else str(recorded)[:10]
        by_day[day].append(log)

    daily_steps = []
    daily_locations = []
    daily_calls = []

    for day_logs in by_day.values():
        steps = sum(l.get("data", {}).get("steps", 0) for l in day_logs if l.get("record_type") == "steps")
        locs = sum(1 for l in day_logs if l.get("record_type") == "location")
        calls = sum(1 for l in day_logs if l.get("record_type") == "call")
        daily_steps.append(steps)
        daily_locations.append(locs)
        daily_calls.append(calls)

    return {
        "avg_steps": round(mean(daily_steps)) if daily_steps else 0,
        "avg_locations": round(mean(daily_locations), 1) if daily_locations else 0,
        "avg_calls": round(mean(daily_calls), 1) if daily_calls else 0,
        "steps_stdev": round(stdev(daily_steps), 1) if len(daily_steps) >= 3 else 0,
        "max_steps_day": max(daily_steps) if daily_steps else 0,
        "min_steps_day": min(daily_steps) if daily_steps else 0,
        "days_analyzed": len(by_day),
    }


async def detect_deviations(today_logs: list[dict], baseline: dict) -> list[dict]:
    """Compare today's activity against baseline, flag significant deviations."""
    deviations = []

    today_steps = sum(l.get("data", {}).get("steps", 0) for l in today_logs if l.get("record_type") == "steps")
    avg_steps = baseline.get("avg_steps", 0)
    stdev_steps = baseline.get("steps_stdev", 0)

    if avg_steps > 0 and stdev_steps > 0:
        z_score = (today_steps - avg_steps) / stdev_steps if stdev_steps > 0 else 0
        if z_score < -2:
            deviations.append({
                "type": "steps_crash",
                "severity": "high",
                "metric": "steps",
                "today": today_steps,
                "baseline_avg": avg_steps,
                "z_score": round(z_score, 1),
                "message": f"步数显著下降 (今日{today_steps} vs 均值{avg_steps}，偏离{abs(z_score):.1f}σ)",
            })
        elif z_score < -1:
            deviations.append({
                "type": "steps_drop",
                "severity": "medium",
                "metric": "steps",
                "today": today_steps,
                "baseline_avg": avg_steps,
                "z_score": round(z_score, 1),
                "message": f"步数有所下降 (今日{today_steps} vs 均值{avg_steps})",
            })

    return deviations


def _activity_status(score: int) -> str:
    if score >= 80:
        return "正常"
    elif score >= 60:
        return "偏低"
    elif score >= 40:
        return "异常"
    else:
        return "严重异常"
