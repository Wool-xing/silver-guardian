"""Test seed_demo_data directly to cover auth.py uncovered lines."""
import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from app.core.database import Base
from app.api.auth import seed_demo_data
from app.models import Elder


@pytest.fixture(scope="module")
def engine():
    return create_async_engine("sqlite+aiosqlite:///:memory:")

@pytest.fixture
async def db(engine):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        yield session
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.anyio
async def test_seed_demo_data_creates_elder(db):
    # Fresh DB, no elders
    count = (await db.execute(select(Elder).limit(1))).scalars().first()
    assert count is None
    
    await seed_demo_data("test-user-id", db)
    
    elder = (await db.execute(select(Elder).limit(1))).scalars().first()
    assert elder is not None
    assert elder.name == "张奶奶"

@pytest.mark.anyio
async def test_seed_demo_data_idempotent(db):
    # First call creates
    await seed_demo_data("test-user-id-2", db)
    # Second call should skip (elder exists)
    await seed_demo_data("test-user-id-2", db)
    # Should still only have 1 elder
    count = (await db.execute(select(Elder))).scalars().all()
    assert len(count) == 1
