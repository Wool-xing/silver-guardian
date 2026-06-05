from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models import User, Elder, GuardianElder, Task

router = APIRouter(prefix="/tasks", tags=["tasks"])


class TaskOut(BaseModel):
    id: str
    elder_id: str
    guardian_id: str
    task_type: str
    task_data: dict | None = None
    status: str
    result_summary: str | None = None
    created_at: str | None = None

    model_config = {"from_attributes": True}


class TaskCreate(BaseModel):
    elder_id: str
    task_type: str
    task_data: dict | None = None
    model_config = {"extra": "forbid"}


class TaskUpdate(BaseModel):
    task_type: str | None = None
    task_data: dict | None = None
    status: str | None = None
    model_config = {"extra": "forbid"}


class TaskList(BaseModel):
    items: list[TaskOut]
    total: int
    page: int
    page_size: int
    pages: int


@router.get("/", response_model=TaskList)
async def list_tasks(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    base_q = select(Task).where(Task.guardian_id == user.id).order_by(Task.created_at.desc())
    total = (await db.execute(select(func.count()).select_from(base_q.subquery()))).scalar() or 0
    offset = (page - 1) * page_size
    items = (await db.execute(base_q.offset(offset).limit(page_size))).scalars().all()
    result = []
    for t in items:
        d = {c.name: getattr(t, c.name) for c in t.__table__.columns}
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


@router.post("/", response_model=TaskOut, status_code=201)
async def create_task(data: TaskCreate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    bond = (await db.execute(select(GuardianElder).where(GuardianElder.elder_id == data.elder_id, GuardianElder.guardian_id == user.id))).scalars().first()
    if not bond:
        raise HTTPException(status_code=403, detail="无权限为该老人创建任务")
    task = Task(elder_id=data.elder_id, guardian_id=user.id, task_type=data.task_type, task_data=data.task_data)
    db.add(task)
    await db.flush()
    await db.commit()
    await db.refresh(task)
    d = {c.name: getattr(task, c.name) for c in task.__table__.columns}
    if d.get("created_at"):
        d["created_at"] = str(d["created_at"])
    return d


@router.put("/{task_id}", response_model=TaskOut)
async def update_task(task_id: str, data: TaskUpdate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    task = (await db.execute(select(Task).where(Task.id == task_id, Task.guardian_id == user.id))).scalars().first()
    if not task:
        raise HTTPException(status_code=404, detail="任务未找到")
    for k, v in data.model_dump(exclude_unset=True).items():
        if v is not None:
            setattr(task, k, v)
    await db.commit()
    await db.refresh(task)
    d = {c.name: getattr(task, c.name) for c in task.__table__.columns}
    if d.get("created_at"):
        d["created_at"] = str(d["created_at"])
    return d


@router.post("/{task_id}/complete", response_model=TaskOut)
async def complete_task(
    task_id: str,
    result_summary: str = Query(""),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    task = (await db.execute(select(Task).where(Task.id == task_id, Task.guardian_id == user.id))).scalars().first()
    if not task:
        raise HTTPException(status_code=404, detail="任务未找到")
    task.status = "done"
    task.result_summary = result_summary or "已完成"
    await db.commit()
    await db.refresh(task)
    d = {c.name: getattr(task, c.name) for c in task.__table__.columns}
    if d.get("created_at"):
        d["created_at"] = str(d["created_at"])
    return d
