"""Health vitals API — blood pressure, blood sugar, weight, heart rate tracking + trends + AI analysis."""
from datetime import date, timedelta
from collections import defaultdict

from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models import User, Elder, GuardianElder, HealthVital

router = APIRouter(tags=["health"])


class VitalOut(BaseModel):
    id: str
    elder_id: str
    vital_type: str
    value: str
    unit: str | None = None
    notes: str | None = None
    recorded_at: str
    recorded_by: str | None = None

    model_config = {"from_attributes": True}


class VitalCreate(BaseModel):
    vital_type: str  # blood_pressure, blood_sugar, weight, heart_rate, temperature
    value: str
    unit: str = ""
    notes: str = ""
    recorded_by: str = "guardian"
    model_config = {"extra": "forbid"}


router_vitals = APIRouter(prefix="/elders/{elder_id}/vitals", tags=["vitals"])


@router_vitals.get("/", response_model=list[VitalOut])
async def list_vitals(
    elder_id: str,
    vital_type: str | None = Query(None),
    days: int = Query(30, le=365),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await _verify_guardian(db, user.id, elder_id)
    cutoff = date.today() - timedelta(days=days)
    q = select(HealthVital).where(HealthVital.elder_id == elder_id, HealthVital.recorded_at >= cutoff)
    if vital_type:
        q = q.where(HealthVital.vital_type == vital_type)
    items = (await db.execute(q.order_by(HealthVital.recorded_at.desc()))).scalars().all()

    result = []
    for v in items:
        d = {c.name: getattr(v, c.name) for c in v.__table__.columns}
        d["recorded_at"] = str(d["recorded_at"])
        result.append(d)
    return result


@router_vitals.post("/", response_model=VitalOut, status_code=201)
async def record_vital(elder_id: str, data: VitalCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await _verify_guardian(db, user.id, elder_id)
    vital = HealthVital(elder_id=elder_id, **data.model_dump())
    db.add(vital)
    await db.commit()
    await db.refresh(vital)
    d = {c.name: getattr(vital, c.name) for c in vital.__table__.columns}
    d["recorded_at"] = str(d["recorded_at"])
    return d


@router_vitals.get("/trends")
async def vital_trends(
    elder_id: str,
    days: int = Query(90, le=365),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get health trends with AI analysis."""
    await _verify_guardian(db, user.id, elder_id)
    cutoff = date.today() - timedelta(days=days)
    vitals = (await db.execute(
        select(HealthVital).where(HealthVital.elder_id == elder_id, HealthVital.recorded_at >= cutoff).order_by(HealthVital.recorded_at.asc())
    )).scalars().all()

    by_type = defaultdict(list)
    for v in vitals:
        by_type[v.vital_type].append({"value": v.value, "unit": v.unit, "date": str(v.recorded_at)[:10]})

    trends = {}
    for vtype, records in by_type.items():
        analysis = _analyze_vital_trend(vtype, records)
        trends[vtype] = {
            "records": records[-90:],  # last 90 data points
            "count": len(records),
            "latest": records[-1] if records else None,
            "analysis": analysis,
        }

    # AI health summary
    summary = await _generate_health_summary(trends)

    return {"trends": trends, "summary": summary, "days_analyzed": days}


async def _verify_guardian(db: AsyncSession, user_id: str, elder_id: str):
    from app.models import GuardianElder
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == elder_id, GuardianElder.guardian_id == user_id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限访问该老人数据")


def _analyze_vital_trend(vital_type: str, records: list[dict]) -> dict:
    """Rule-based trend analysis for health vitals."""
    if not records:
        return {"status": "no_data", "message": "暂无数据"}

    latest = records[-1]["value"]

    if vital_type == "blood_pressure":
        try:
            parts = latest.split("/")
            systolic = int(parts[0])
            diastolic = int(parts[1]) if len(parts) > 1 else 0
        except (ValueError, IndexError):
            return {"status": "unknown", "message": "数据格式异常", "value": latest}

        if systolic >= 140 or diastolic >= 90:
            return {"status": "high", "severity": "warning", "message": f"血压偏高 ({latest})，建议就医检查", "value": latest}
        elif systolic >= 130:
            return {"status": "elevated", "severity": "info", "message": f"血压略高 ({latest})，注意饮食和运动", "value": latest}
        elif systolic < 90 or diastolic < 60:
            return {"status": "low", "severity": "warning", "message": f"血压偏低 ({latest})，注意观察", "value": latest}
        return {"status": "normal", "message": f"血压正常 ({latest})", "value": latest}

    elif vital_type == "blood_sugar":
        try:
            sugar = float(latest)
        except ValueError:
            return {"status": "unknown", "message": "数据格式异常", "value": latest}

        if sugar >= 11.1:
            return {"status": "very_high", "severity": "critical", "message": f"血糖严重偏高 ({latest} mmol/L)，需立即就医", "value": latest}
        elif sugar >= 7.0:
            return {"status": "high", "severity": "warning", "message": f"血糖偏高 ({latest} mmol/L)，建议就医", "value": latest}
        elif sugar < 3.9:
            return {"status": "low", "severity": "warning", "message": f"血糖偏低 ({latest} mmol/L)，可能有低血糖风险", "value": latest}
        return {"status": "normal", "message": f"血糖正常 ({latest} mmol/L)", "value": latest}

    elif vital_type == "weight":
        try:
            weight = float(latest)
        except ValueError:
            return {"status": "unknown", "message": "数据格式异常", "value": latest}

        if len(records) >= 3:
            first_weight = float(records[0]["value"])
            change = weight - first_weight
            if abs(change) >= 3:
                direction = "增加" if change > 0 else "减少"
                return {"status": "change", "message": f"体重{direction} {abs(change):.1f}kg，注意监测", "value": latest, "change_kg": round(change, 1)}
        return {"status": "stable", "message": f"体重 {weight}kg", "value": latest}

    return {"status": "recorded", "message": f"已记录", "value": latest}


async def _generate_health_summary(trends: dict) -> str:
    """Generate AI health summary from trends."""
    warnings = []
    for vtype, data in trends.items():
        analysis = data.get("analysis", {})
        if analysis.get("severity") in ("warning", "critical"):
            warnings.append(analysis["message"])

    if not warnings:
        return "近期各项健康指标正常，请继续保持良好的生活习惯。"

    try:
        from app.services.ai_client import ask_ai
        prompt = f"""根据以下老人健康数据异常，生成50字以内的关心建议：
异常: {'; '.join(warnings[:3])}
请用温暖关切的语气给出建议。"""
        result = await ask_ai(prompt, max_tokens=100)
        return result.strip() if result else "、".join(warnings)
    except Exception:
        return "、".join(warnings)
