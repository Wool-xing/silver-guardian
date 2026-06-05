from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models import User, Elder, GuardianElder

router = APIRouter(prefix="/family", tags=["family"])


class FamilyMemberOut(BaseModel):
    guardian_id: str
    guardian_phone: str | None = None
    guardian_name: str | None = None
    relationship: str
    permissions: dict | None = None


class FamilyAddRequest(BaseModel):
    elder_id: str
    guardian_phone: str
    relationship: str
    model_config = {"extra": "forbid"}


class FamilyList(BaseModel):
    items: list[FamilyMemberOut]
    total: int


@router.get("/{elder_id}", response_model=FamilyList)
async def list_family(elder_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    # Verify requester is a guardian
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限查看")

    rows = (await db.execute(
        select(GuardianElder, User.phone, User.full_name)
        .join(User, User.id == GuardianElder.guardian_id)
        .where(GuardianElder.elder_id == elder_id)
    )).all()

    items = [FamilyMemberOut(
        guardian_id=ge.guardian_id,
        guardian_phone=phone,
        guardian_name=name,
        relationship=ge.relation,
        permissions=ge.permissions,
    ) for ge, phone, name in rows]
    return {"items": items, "total": len(items)}


@router.post("/{elder_id}", response_model=FamilyMemberOut)
async def add_family(elder_id: str, data: FamilyAddRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    # Verify requester is a guardian
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="只有现有守护者才能添加新成员")

    # Find the new guardian by phone
    new_guardian = (await db.execute(select(User).where(User.phone == data.guardian_phone))).scalars().first()
    if not new_guardian:
        raise HTTPException(status_code=404, detail="该手机号未注册，请邀请对方先注册")

    # Check not already bound
    existing = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == elder_id, GuardianElder.guardian_id == new_guardian.id))).scalars().first()
    if existing:
        raise HTTPException(status_code=400, detail="该成员已是老人守护者")

    ge = GuardianElder(
        guardian_id=new_guardian.id,
        elder_id=elder_id,
        relation=data.relationship,
        permissions={"view_activity": True, "view_location": True},
    )
    db.add(ge)
    await db.commit()
    await db.refresh(ge)
    return FamilyMemberOut(
        guardian_id=ge.guardian_id,
        guardian_phone=data.guardian_phone,
        guardian_name=new_guardian.full_name,
        relationship=ge.relation,
        permissions=ge.permissions,
    )


@router.delete("/{elder_id}/{guardian_id}")
async def remove_family(elder_id: str, guardian_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限操作")
    target = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == elder_id, GuardianElder.guardian_id == guardian_id))).scalars().first()
    if not target:
        raise HTTPException(status_code=404, detail="成员未找到")
    await db.delete(target)
    await db.commit()
    return {"ok": True}
