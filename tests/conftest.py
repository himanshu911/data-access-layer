import pytest
from typing import AsyncGenerator
from sqlmodel import SQLModel
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.repository import UserRepository
from app.main import app, get_session, get_redis, get_user_repo

# 1) In-memory SQLite engine + session factory
@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"

@pytest.fixture()
async def engine():
    url = "sqlite+aiosqlite:///:memory:"
    engine = create_async_engine(url, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    yield engine
    await engine.dispose()

@pytest.fixture
async def session(engine) -> AsyncGenerator[AsyncSession, None]:
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        yield session

# 2) Fake Redis using fakeredis
import fakeredis.aioredis as aioredis

@pytest.fixture
async def redis():
    client = await aioredis.FakeRedis.from_url("redis://localhost", decode_responses=True)
    yield client
    await client.flushall()
    await client.close()

# 3) Repository instance
@pytest.fixture
def user_repo(session, redis):
    return UserRepository(session, redis)

# 4) Override FastAPI dependencies for endpoint tests

@pytest.fixture(autouse=True)
def override_dependencies(monkeypatch, session, redis):
    async def _get_session_override():
        async_session = async_sessionmaker(session.bind, class_=AsyncSession, expire_on_commit=False)
        async with async_session() as s:
            yield s

    async def _get_redis_override():
        yield redis

    async def _get_user_repo_override():
        yield UserRepository(session, redis)

    app.dependency_overrides[get_session] = _get_session_override
    app.dependency_overrides[get_redis] = _get_redis_override
    app.dependency_overrides[get_user_repo] = _get_user_repo_override

    yield
    app.dependency_overrides.clear()
