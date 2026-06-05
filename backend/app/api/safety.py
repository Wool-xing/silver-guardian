"""Safety API — geo-fencing + emergency SOS."""
from math import radians, sin, cos, sqrt, asin
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models import User, Elder, GuardianElder, GeoFence, GeoFenceLog, Alert, ActivityLog

router = APIRouter(tags=["safety"])


# ── Geo-Fencing ──

class GeoFenceOut(BaseModel):
    id: str
    elder_id: str
    name: str
    center_lat: float
    center_lng: float
    radius_meters: int
    is_active: bool

    model_config = {"from_attributes": True}


class GeoFenceCreate(BaseModel):
    name: str
    center_lat: float
    center_lng: float
    radius_meters: int = 500
    model_config = {"extra": "forbid"}


router_fences = APIRouter(prefix="/elders/{elder_id}/geofences", tags=["geofences"])


@router_fences.get("/", response_model=list[GeoFenceOut])
async def list_fences(elder_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await _verify_guardian(db, user.id, elder_id)
    result = await db.execute(select(GeoFence).where(GeoFence.elder_id == elder_id, GeoFence.is_active == True))
    return result.scalars().all()


@router_fences.post("/", response_model=GeoFenceOut, status_code=201)
async def create_fence(elder_id: str, data: GeoFenceCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await _verify_guardian(db, user.id, elder_id)
    fence = GeoFence(elder_id=elder_id, **data.model_dump())
    db.add(fence)
    await db.commit()
    await db.refresh(fence)
    return fence


@router_fences.delete("/{fence_id}")
async def delete_fence(elder_id: str, fence_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await _verify_guardian(db, user.id, elder_id)
    fence = (await db.execute(select(GeoFence).where(GeoFence.id == fence_id, GeoFence.elder_id == elder_id))).scalars().first()
    if not fence:
        raise HTTPException(status_code=404, detail="围栏未找到")
    fence.is_active = False
    await db.commit()
    return {"ok": True}


class LocationCheck(BaseModel):
    lat: float
    lng: float
    location_name: str = ""


@router_fences.post("/check")
async def check_location(elder_id: str, loc: LocationCheck, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Check current location against all active geo-fences. Log exit events."""
    await _verify_guardian(db, user.id, elder_id)
    fences = (await db.execute(select(GeoFence).where(GeoFence.elder_id == elder_id, GeoFence.is_active == True))).scalars().all()

    results = []
    alerts_to_create = []

    for fence in fences:
        distance = _haversine(loc.lat, loc.lng, fence.center_lat, fence.center_lng)
        inside = distance <= fence.radius_meters

        # Check last known state
        last_log = (await db.execute(
            select(GeoFenceLog).where(GeoFenceLog.fence_id == fence.id, GeoFenceLog.elder_id == elder_id).order_by(GeoFenceLog.occurred_at.desc()).limit(1)
        )).scalars().first()

        event = None
        if inside and (not last_log or last_log.event_type == "exit"):
            event = "enter"
            db.add(GeoFenceLog(elder_id=elder_id, fence_id=fence.id, event_type="enter", lat=loc.lat, lng=loc.lng))
        elif not inside and last_log and last_log.event_type == "enter":
            event = "exit"
            db.add(GeoFenceLog(elder_id=elder_id, fence_id=fence.id, event_type="exit", lat=loc.lat, lng=loc.lng))
            alerts_to_create.append(Alert(
                elder_id=elder_id, alert_type="geo_leave", severity="high",
                title=f"已离开「{fence.name}」安全区域",
                description=f"老人在 {loc.location_name or '未知位置'} (距离围栏中心 {distance:.0f}m)",
            ))

        results.append({
            "fence_id": fence.id, "fence_name": fence.name,
            "distance_meters": round(distance),
            "inside": inside, "event": event,
        })

    for alert in alerts_to_create:
        db.add(alert)
    await db.commit()

    return {
        "location": {"lat": loc.lat, "lng": loc.lng, "name": loc.location_name},
        "fences_checked": results,
        "alerts_created": len(alerts_to_create),
    }


# ── Emergency SOS ──

router_sos = APIRouter(prefix="/elders/{elder_id}/sos", tags=["sos"])


class SOSRequest(BaseModel):
    message: str = ""
    lat: float | None = None
    lng: float | None = None
    model_config = {"extra": "forbid"}


@router_sos.post("/")
async def trigger_sos(elder_id: str, data: SOSRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Trigger emergency SOS — notify all guardians and create alert."""
    await _verify_guardian(db, user.id, elder_id)

    elder = (await db.execute(select(Elder).where(Elder.id == elder_id))).scalars().first()
    if not elder:
        raise HTTPException(status_code=404, detail="老人未找到")

    # Get all guardians
    bonds = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == elder_id))).scalars().all()
    guardian_count = len(bonds)

    # Create critical alert
    location_text = f" 位置: ({data.lat}, {data.lng})" if data.lat else ""
    db.add(Alert(
        elder_id=elder_id, alert_type="sos", severity="critical",
        title=f"🚨 紧急求助 — {elder.name}",
        description=f"收到 {elder.name} 的紧急求助信号！{data.message}{location_text}\n已通知 {guardian_count} 位守护者。请立即联系老人或拨打120。",
    ))

    # Log as activity
    db.add(ActivityLog(
        elder_id=elder_id, record_type="sos",
        data={"message": data.message, "lat": data.lat, "lng": data.lng, "triggered_by": user.full_name or user.phone},
    ))

    await db.commit()

    return {
        "status": "triggered",
        "elder_name": elder.name,
        "guardians_notified": guardian_count,
        "emergency_contacts": elder.emergency_contacts or {},
        "instructions": [
            "📞 立即拨打老人电话确认状况",
            "🚑 如无法联系，立即拨打120急救",
            "📍 查看老人当前位置，前往协助",
            "👮 必要时拨打110报警求助",
        ],
    }


def _haversine(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Calculate distance between two points in meters."""
    R = 6371000
    dlat = radians(lat2 - lat1)
    dlng = radians(lng2 - lng1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlng / 2) ** 2
    return R * 2 * asin(sqrt(a))


async def _verify_guardian(db: AsyncSession, user_id: str, elder_id: str):
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == elder_id, GuardianElder.guardian_id == user_id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限访问该老人数据")
