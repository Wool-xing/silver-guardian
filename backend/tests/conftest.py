import asyncio
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from slowapi import Limiter

from app.core.database import Base, get_db
import app.models  # noqa: F401 — register models with Base.metadata before create_all

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

# Replace limiter with high-limit version for tests BEFORE any main.py import
import app.core.limiter as limiter_mod
limiter_mod.limiter = Limiter(key_func=limiter_mod.get_remote_address_proxy, default_limits=["1000/minute"])


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def engine():
    e = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with e.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield e
    async with e.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await e.dispose()


@pytest.fixture
async def db(engine):
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session


@pytest.fixture
async def client(engine):
    from app.main import app

    # Clear rate limit storage between test functions to avoid 429
    from app.core.limiter import limiter
    try:
        limiter._limiter.storage.reset()
    except Exception:
        pass

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async def override_get_db():
        async with session_factory() as session:
            try:
                yield session
            finally:
                await session.close()

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c

    app.dependency_overrides.clear()


@pytest.fixture
async def auth_headers(client):
    r = await client.post("/auth/login", json={"phone": "13800000001", "password": "test1234"})
    if r.status_code != 200:
        r = await client.post("/auth/register", json={"phone": "13800000001", "password": "test1234", "full_name": "李四"})
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
