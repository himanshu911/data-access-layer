import pytest
import json
from app.repository import UserRepository
from app.schemas import UserCreate
from app.models import User
from app.repository import DateTimeEncoder

@pytest.mark.anyio
async def test_create_and_get(user_repo: UserRepository):
    # Initially no user
    assert await user_repo.get(1) is None

    # Create
    uc = UserCreate(email="a@x.com", name="Alice")
    user = await user_repo.create(uc)
    assert isinstance(user, User)
    assert user.id == 1
    assert user.email == "a@x.com"

    # Cached single get
    # First get hits DB then writes cache
    user_db = await user_repo.get(user.id)
    assert user_db.id == 1

    # Directly inspect redis key
    key = f"user:{user.id}"
    cached = await user_repo.redis.get(key)
    assert cached is not None

    # Next get should come from cache
    await user_repo.redis.flushall()  # clear to simulate miss
    # Actually, flushall clears cache; better: simulate cache hit:
    await user_repo.redis.set(key, json.dumps(user.model_dump(), cls=DateTimeEncoder), ex=60)
    user_cached = await user_repo.get(user.id)
    assert user_cached.id == user.id

@pytest.mark.anyio
async def test_list_pagination_and_cache(user_repo: UserRepository):
    # Create 3 users
    for i in range(3):
        await user_repo.create(UserCreate(email=f"{i}@x.com", name=str(i)))

    # Version should be 3 (3 writes)
    version = await user_repo.redis.get(user_repo.list_version_key)
    assert version == "3"

    # First list: miss → DB hit
    users = await user_repo.list(skip=0, limit=2)
    assert len(users) == 2

    # Key should exist
    key = f"users:v={version}:skip=0:limit=2"
    cached = await user_repo.redis.get(key)
    assert cached is not None

    # Second list: hit → no new DB insertion, but returns same
    users2 = await user_repo.list(skip=0, limit=2)
    assert [u.id for u in users2] == [u.id for u in users]
