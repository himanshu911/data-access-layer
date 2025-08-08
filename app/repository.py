import logging
from typing import List, Optional
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from redis.asyncio import Redis
import json
from datetime import datetime

from app.errors import UserNotFoundError
from app.models import User
from app.schemas import UserCreate

log = logging.getLogger(__name__)

class DateTimeEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

class UserRepository:
    def __init__(self, session: AsyncSession, redis: Redis):
        self.session = session
        self.redis = redis
        self.ttl = 60  # seconds to cache each user
        self.list_version_key = "users:version"

    async def create(self, user_in: UserCreate) -> User:
        log.info("Creating user in DB", extra={"email": user_in.email})
        user = User.model_validate(user_in)
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        # Invalidate caches:
        await self.redis.incr(self.list_version_key)
        await self.redis.delete(f"user:{user.id}")
        log.info("User created and caches invalidated", extra={"user_id": user.id})
        return user

    async def get(self, user_id: int) -> Optional[User]:
        key = f"user:{user_id}"
        log.info("Attempting cache lookup", extra={"cache_key": key})
        cached = await self.redis.get(key)
        if cached:
            log.info("Cache hit", extra={"user_id": user_id})
            data = json.loads(cached)
            # create ORM/pydantic hybrid from dict
            return User.model_validate(data)
        
        log.info("Cache miss — querying DB", extra={"user_id": user_id})
        result = await self.session.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        if not user:
            raise UserNotFoundError(user_id)
        
        log.info("Populating cache", extra={"user_id": user_id})
        payload = user.model_dump()
        result = await self.redis.set(key, json.dumps(payload, cls=DateTimeEncoder), ex=self.ttl)
        return user
    

    async def list(self, skip: int = 0, limit: int = 10) -> List[User]:
         # 1) Read current version
        version = await self.redis.get(self.list_version_key) or "0"
        key = f"users:v={version}:skip={skip}:limit={limit}"
        log.info("List cache lookup", extra={"cache_key": key})

        cached = await self.redis.get(key)
        if cached:
            log.info("List cache hit", extra={"version": version})
            data_list = json.loads(cached)
            return [User.model_validate(item) for item in data_list]
        
        log.info("List cache miss — querying DB", extra={"skip": skip, "limit": limit})
        result = await self.session.execute(
            select(User).offset(skip).limit(limit)
        )
        users = result.scalars().all()

        log.info("Populating list cache", extra={"version": version})
        payload = [u.model_dump() for u in users]
        await self.redis.set(key, json.dumps(payload, cls=DateTimeEncoder), ex=self.ttl)

        return users
