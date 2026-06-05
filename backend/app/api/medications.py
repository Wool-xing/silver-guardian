from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models import User, Elder, GuardianElder, Medication, MedicationLog

router = APIRouter(prefix="/medications", tags=["medications"])


class MedicationOut(BaseModel):
    id: str
    elder_id: str
    drug_name: str
    dosage: str | None = None
    frequency: str | None = None
    reminder_times: list | dict | None = None
    start_date: str | None = None
    end_date: str | None = None

    model_config = {"from_attributes": True}


class MedicationCreate(BaseModel):
    elder_id: str
    drug_name: str
    dosage: str = ""
    frequency: str = "daily"
    reminder_times: list | None = None
    start_date: str | None = None
    end_date: str | None = None
    model_config = {"extra": "forbid"}


class MedicationList(BaseModel):
    items: list[MedicationOut]
    total: int
    page: int
    page_size: int
    pages: int


class LogOut(BaseModel):
    id: str
    medication_id: str
    taken_at: str
    confirmed_by: str | None = None

    model_config = {"from_attributes": True}


class LogList(BaseModel):
    items: list[LogOut]
    total: int


@router.get("/{elder_id}", response_model=MedicationList)
async def list_medications(
    elder_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限访问")
    base_q = select(Medication).where(Medication.elder_id == elder_id)
    total = (await db.execute(select(func.count()).select_from(base_q.subquery()))).scalar() or 0
    offset = (page - 1) * page_size
    items = (await db.execute(base_q.offset(offset).limit(page_size))).scalars().all()
    result = []
    for m in items:
        d = {c.name: getattr(m, c.name) for c in m.__table__.columns}
        if d.get("start_date"):
            d["start_date"] = str(d["start_date"])
        if d.get("end_date"):
            d["end_date"] = str(d["end_date"])
        result.append(d)
    return {
        "items": result,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": max(1, (total + page_size - 1) // page_size),
    }


@router.post("/", response_model=MedicationOut, status_code=201)
async def create_medication(data: MedicationCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == data.elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限访问")
    from datetime import date
    med = Medication(
        elder_id=data.elder_id, drug_name=data.drug_name, dosage=data.dosage,
        frequency=data.frequency, reminder_times=data.reminder_times,
        start_date=date.fromisoformat(data.start_date) if data.start_date else None,
        end_date=date.fromisoformat(data.end_date) if data.end_date else None,
    )
    db.add(med)
    await db.flush()
    await db.commit()
    await db.refresh(med)
    d = {c.name: getattr(med, c.name) for c in med.__table__.columns}
    if d.get("start_date"):
        d["start_date"] = str(d["start_date"])
    if d.get("end_date"):
        d["end_date"] = str(d["end_date"])
    return d


@router.put("/{medication_id}", response_model=MedicationOut)
async def update_medication(medication_id: str, data: MedicationCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    med = (await db.execute(select(Medication).where(Medication.id == medication_id))).scalars().first()
    if not med:
        raise HTTPException(status_code=404, detail="用药未找到")
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == med.elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限操作")
    for k, v in data.model_dump(exclude_unset=True, exclude={"start_date", "end_date"}).items():
        if v is not None:
            setattr(med, k, v)
    from datetime import date
    if data.start_date:
        med.start_date = date.fromisoformat(data.start_date)
    if data.end_date:
        med.end_date = date.fromisoformat(data.end_date)
    await db.commit()
    await db.refresh(med)
    d = {c.name: getattr(med, c.name) for c in med.__table__.columns}
    if d.get("start_date"):
        d["start_date"] = str(d["start_date"])
    if d.get("end_date"):
        d["end_date"] = str(d["end_date"])
    return d


@router.delete("/{medication_id}")
async def delete_medication(medication_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    med = (await db.execute(select(Medication).where(Medication.id == medication_id))).scalars().first()
    if not med:
        raise HTTPException(status_code=404, detail="用药未找到")
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == med.elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限操作")
    await db.delete(med)
    await db.commit()
    return {"ok": True}


@router.post("/{medication_id}/log", response_model=LogOut)
async def log_taken(medication_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    med = (await db.execute(select(Medication).where(Medication.id == medication_id))).scalars().first()
    if not med:
        raise HTTPException(status_code=404, detail="用药未找到")
    log = MedicationLog(medication_id=medication_id, confirmed_by="guardian")
    db.add(log)
    await db.flush()
    await db.commit()
    await db.refresh(log)
    d = {c.name: getattr(log, c.name) for c in log.__table__.columns}
    d["taken_at"] = str(d["taken_at"])
    return d


@router.get("/{medication_id}/logs", response_model=LogList)
async def list_logs(medication_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    med = (await db.execute(select(Medication).where(Medication.id == medication_id))).scalars().first()
    if not med:
        raise HTTPException(status_code=404, detail="用药未找到")
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == med.elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限访问")
    items = (await db.execute(select(MedicationLog).where(MedicationLog.medication_id == medication_id).order_by(MedicationLog.taken_at.desc()).limit(30))).scalars().all()
    result = []
    for l in items:
        d = {c.name: getattr(l, c.name) for c in l.__table__.columns}
        d["taken_at"] = str(d["taken_at"])
        result.append(d)
    return {"items": result, "total": len(result)}


# ── Medication Intelligence ──

@router.get("/{elder_id}/interactions")
async def check_drug_interactions(elder_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限访问")
    meds = (await db.execute(select(Medication).where(Medication.elder_id == elder_id))).scalars().all()
    if len(meds) < 2:
        return {"interactions": [], "safe": True}

    from app.services.medication_intelligence import check_interactions
    drug_names = [m.drug_name for m in meds]
    interactions = check_interactions(drug_names)
    return {"interactions": interactions, "safe": len(interactions) == 0, "medications_checked": len(meds)}


@router.get("/{medication_id}/adherence")
async def medication_adherence(medication_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    med = (await db.execute(select(Medication).where(Medication.id == medication_id))).scalars().first()
    if not med:
        raise HTTPException(status_code=404, detail="用药未找到")
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == med.elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限操作")

    logs = (await db.execute(select(MedicationLog).where(MedicationLog.medication_id == medication_id))).scalars().all()
    log_dicts = [{"taken_at": str(l.taken_at), "confirmed_by": l.confirmed_by} for l in logs]

    from app.services.medication_intelligence import calculate_adherence, predict_refill
    med_dict = {
        "id": med.id, "drug_name": med.drug_name, "dosage": med.dosage,
        "frequency": med.frequency, "reminder_times": med.reminder_times,
        "start_date": str(med.start_date) if med.start_date else None,
    }
    adherence = calculate_adherence(med_dict, log_dicts)
    refill = predict_refill(med_dict, adherence)

    return {"medication": med_dict, "adherence": adherence, "refill": refill}
