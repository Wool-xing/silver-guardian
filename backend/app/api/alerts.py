from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models import User, Elder, GuardianElder, Alert

router = APIRouter(prefix="/alerts", tags=["alerts"])


class AlertOut(BaseModel):
    id: str
    elder_id: str
    alert_type: str
    severity: str
    title: str
    description: str | None = None
    is_resolved: bool
    created_at: str | None = None

    model_config = {"from_attributes": True}


class AlertCreate(BaseModel):
    elder_id: str
    alert_type: str
    title: str
    description: str = ""
    severity: str = "medium"
    model_config = {"extra": "forbid"}


class AlertList(BaseModel):
    items: list[AlertOut]
    total: int
    page: int
    page_size: int
    pages: int


class FraudCheckRequest(BaseModel):
    elder_id: str
    check_type: str  # sms, call, link, account
    content: str
    model_config = {"extra": "forbid"}


class FraudCheckResult(BaseModel):
    is_suspicious: bool
    risk_level: str  # low, medium, high
    reason: str
    recommendations: list[str] = []
    signal_count: int = 0


@router.get("/{elder_id}", response_model=AlertList)
async def list_alerts(
    elder_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限访问")
    base_q = select(Alert).where(Alert.elder_id == elder_id).order_by(Alert.created_at.desc())
    total = (await db.execute(select(func.count()).select_from(base_q.subquery()))).scalar() or 0
    offset = (page - 1) * page_size
    items = (await db.execute(base_q.offset(offset).limit(page_size))).scalars().all()
    result = []
    for a in items:
        d = {c.name: getattr(a, c.name) for c in a.__table__.columns}
        if d.get("created_at"):
            d["created_at"] = str(d["created_at"])
        result.append(d)
    return {
        "items": result,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": max(1, (total + page_size - 1) // page_size),
    }


@router.post("/", response_model=AlertOut, status_code=201)
async def create_alert(data: AlertCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == data.elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限访问")
    alert = Alert(elder_id=data.elder_id, alert_type=data.alert_type, title=data.title, description=data.description, severity=data.severity)
    db.add(alert)
    await db.flush()
    await db.commit()
    await db.refresh(alert)
    d = {c.name: getattr(alert, c.name) for c in alert.__table__.columns}
    if d.get("created_at"):
        d["created_at"] = str(d["created_at"])
    return d


@router.put("/{alert_id}/resolve")
async def resolve_alert(alert_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    alert = (await db.execute(select(Alert).where(Alert.id == alert_id))).scalars().first()
    if not alert:
        raise HTTPException(status_code=404, detail="告警未找到")
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == alert.elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限操作")
    alert.is_resolved = True
    alert.resolved_by = user.id
    await db.commit()
    return {"ok": True}


@router.post("/fraud-check", response_model=FraudCheckResult)
async def fraud_check(data: FraudCheckRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == data.elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限访问")

    # Use behavioral fraud detector (rule-based + AI)
    from app.services.fraud_detector import detect_fraud
    result = await detect_fraud(data.content)

    # Auto-create alert for high/critical risk
    if result["risk_level"] in ("high", "critical"):
        signals_text = "\n".join(
            f"- {s['type']}: {s['explanation']}" for s in result["matched_signals"][:3]
        )
        db.add(Alert(
            elder_id=data.elder_id, alert_type="fraud", severity="critical",
            title=f"🚨 {'高危' if result['risk_level'] == 'critical' else '疑似'}诈骗预警: {data.check_type}",
            description=f"检测到 {result['signal_count']} 个诈骗信号:\n{signals_text}\n\n原始内容: {data.content[:300]}",
        ))
        await db.commit()

    reason = result["ai_reasoning"] or (
        "、".join(s["explanation"] for s in result["matched_signals"][:2])
        if result["matched_signals"] else "未检测到已知诈骗模式"
    )

    return FraudCheckResult(
        is_suspicious=result["is_fraud"],
        risk_level=result["risk_level"],
        reason=reason,
        recommendations=result.get("recommendations", []),
        signal_count=result.get("signal_count", 0),
    )
