from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models import User, Elder, GuardianElder

router = APIRouter(prefix="/elders", tags=["elders"])


class ElderOut(BaseModel):
    id: str
    phone: str | None = None
    name: str
    birthday: str | None = None
    address: str | None = None
    emergency_contacts: dict | None = None
    medical_notes: str | None = None
    relationship: str | None = None

    model_config = {"from_attributes": True}


class ElderCreate(BaseModel):
    name: str
    phone: str = ""
    birthday: str | None = None
    address: str = ""
    emergency_contacts: dict | None = None
    medical_notes: str = ""
    relationship: str = ""
    model_config = {"extra": "forbid"}


class ElderList(BaseModel):
    items: list[ElderOut]
    total: int
    page: int
    page_size: int
    pages: int


@router.get("/", response_model=ElderList)
async def list_elders(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    base_q = (
        select(Elder, GuardianElder.relation)
        .join(GuardianElder, GuardianElder.elder_id == Elder.id)
        .where(GuardianElder.guardian_id == user.id)
    )
    # Count
    total = (await db.execute(select(func.count()).select_from(base_q.subquery()))).scalar() or 0
    # Paginated query
    offset = (page - 1) * page_size
    rows = (await db.execute(base_q.order_by(Elder.name).offset(offset).limit(page_size))).all()

    items = []
    for elder, rel in rows:
        d = {c.name: getattr(elder, c.name) for c in elder.__table__.columns}
        d["relationship"] = rel
        if d.get("birthday"):
            d["birthday"] = str(d["birthday"])
        items.append(ElderOut(**d))
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": max(1, (total + page_size - 1) // page_size),
    }


@router.post("/", response_model=ElderOut, status_code=201)
async def create_elder(data: ElderCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    from datetime import date
    birthday = date.fromisoformat(data.birthday) if data.birthday else None
    elder = Elder(
        name=data.name, phone=data.phone, birthday=birthday,
        address=data.address, emergency_contacts=data.emergency_contacts,
        medical_notes=data.medical_notes,
    )
    db.add(elder)
    await db.flush()
    db.add(GuardianElder(guardian_id=user.id, elder_id=elder.id, relation=data.relationship or "子女", permissions={"view_activity": True, "view_location": True, "manage_meds": True, "manage_tasks": True}))
    await db.commit()
    await db.refresh(elder)
    d = {c.name: getattr(elder, c.name) for c in elder.__table__.columns}
    d["relationship"] = data.relationship
    if d.get("birthday"):
        d["birthday"] = str(d["birthday"])
    return ElderOut(**d)


@router.get("/{elder_id}", response_model=ElderOut)
async def get_elder(elder_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    row = (await db.execute(
        select(Elder, GuardianElder.relation)
        .join(GuardianElder, GuardianElder.elder_id == Elder.id)
        .where(Elder.id == elder_id, GuardianElder.guardian_id == user.id)
    )).first()
    if not row:
        raise HTTPException(status_code=404, detail="老人未找到")
    elder, rel = row
    d = {c.name: getattr(elder, c.name) for c in elder.__table__.columns}
    d["relationship"] = rel
    if d.get("birthday"):
        d["birthday"] = str(d["birthday"])
    return ElderOut(**d)


@router.put("/{elder_id}", response_model=ElderOut)
async def update_elder(elder_id: str, data: ElderCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    row = (await db.execute(
        select(Elder).join(GuardianElder).where(Elder.id == elder_id, GuardianElder.guardian_id == user.id)
    )).first()
    if not row:
        raise HTTPException(status_code=404, detail="老人未找到")
    elder = row[0]
    for k, v in data.model_dump(exclude_unset=True).items():
        if v is not None and k != "birthday":
            setattr(elder, k, v)
    if data.birthday:
        from datetime import date
        elder.birthday = date.fromisoformat(data.birthday)
    await db.commit()
    await db.refresh(elder)
    d = {c.name: getattr(elder, c.name) for c in elder.__table__.columns}
    if d.get("birthday"):
        d["birthday"] = str(d["birthday"])
    return ElderOut(**d)


@router.delete("/{elder_id}")
async def delete_elder(elder_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=404, detail="老人未找到")
    await db.delete(bond)
    await db.commit()
    return {"ok": True}
