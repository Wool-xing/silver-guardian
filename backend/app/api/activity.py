from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models import User, Elder, GuardianElder, ActivityLog, DailyBrief

router = APIRouter(tags=["activity"])


class ActivityOut(BaseModel):
    id: str
    elder_id: str
    record_type: str
    data: dict | None = None
    recorded_at: str | None = None

    model_config = {"from_attributes": True}


class ActivityCreate(BaseModel):
    elder_id: str
    record_type: str
    data: dict | None = None
    model_config = {"extra": "forbid"}


class ActivityList(BaseModel):
    items: list[ActivityOut]
    total: int


@router.post("/activity/", response_model=ActivityOut, status_code=201)
async def log_activity(data: ActivityCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    # Verify guardian access
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == data.elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限访问该老人数据")
    log = ActivityLog(elder_id=data.elder_id, record_type=data.record_type, data=data.data)
    db.add(log)
    await db.flush()
    await db.commit()
    await db.refresh(log)
    d = {c.name: getattr(log, c.name) for c in log.__table__.columns}
    if d.get("recorded_at"):
        d["recorded_at"] = str(d["recorded_at"])
    return d


@router.get("/activity/{elder_id}", response_model=ActivityList)
async def list_activity(
    elder_id: str,
    record_type: str | None = Query(None),
    limit: int = Query(50, le=100),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限访问该老人数据")

    q = select(ActivityLog).where(ActivityLog.elder_id == elder_id)
    if record_type:
        q = q.where(ActivityLog.record_type == record_type)

    items = (await db.execute(q.order_by(ActivityLog.recorded_at.desc()).limit(limit))).scalars().all()
    result = []
    for a in items:
        d = {c.name: getattr(a, c.name) for c in a.__table__.columns}
        if d.get("recorded_at"):
            d["recorded_at"] = str(d["recorded_at"])
        result.append(d)
    return {"items": result, "total": len(result)}


# Briefs
router_briefs = APIRouter(prefix="/briefs", tags=["briefs"])


class BriefOut(BaseModel):
    id: str
    elder_id: str
    brief_date: str
    steps: int
    locations: dict | None = None
    events: dict | None = None
    ai_summary: str | None = None
    anomaly_flag: bool

    model_config = {"from_attributes": True}


class BriefList(BaseModel):
    items: list[BriefOut]
    total: int


@router_briefs.get("/{elder_id}", response_model=BriefList)
async def list_briefs(elder_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限访问")
    items = (await db.execute(select(DailyBrief).where(DailyBrief.elder_id == elder_id).order_by(DailyBrief.brief_date.desc()).limit(7))).scalars().all()
    result = []
    for b in items:
        d = {c.name: getattr(b, c.name) for c in b.__table__.columns}
        d["brief_date"] = str(d["brief_date"])
        result.append(d)
    return {"items": result, "total": len(result)}


@router_briefs.post("/{elder_id}", response_model=BriefOut)
async def generate_brief(elder_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限访问")

    from datetime import datetime, timezone
    today = datetime.now(timezone.utc).date()

    # Aggregate today's activity
    from datetime import datetime, timezone, timedelta
    day_start = datetime(today.year, today.month, today.day, tzinfo=timezone.utc)
    day_end = day_start + timedelta(days=1)
    logs = (await db.execute(
        select(ActivityLog).where(
            ActivityLog.elder_id == elder_id,
            ActivityLog.recorded_at >= day_start,
            ActivityLog.recorded_at < day_end,
        )
    )).scalars().all()

    total_steps = sum(l.data.get("steps", 0) for l in logs if l.record_type == "steps")
    locs = [l.data for l in logs if l.record_type == "location"]
    events_list = [{"type": l.record_type, "description": str(l.data), "time": str(l.recorded_at)} for l in logs]

    summary = f"今日步数: {total_steps}步"
    if total_steps < 1000:
        summary += "，活动偏少，请注意。"
    if any("诈骗" in str(l.data) for l in logs):
        summary += " ⚠️ 检测到可疑来电，请关注。"
        anomaly = True
    else:
        anomaly = False

    brief = DailyBrief(
        elder_id=elder_id, brief_date=today, steps=total_steps,
        locations={"visited": locs}, events={"events": events_list},
        ai_summary=summary, anomaly_flag=anomaly,
    )
    db.add(brief)
    await db.commit()
    await db.refresh(brief)
    d = {c.name: getattr(brief, c.name) for c in brief.__table__.columns}
    d["brief_date"] = str(d["brief_date"])
    return d
