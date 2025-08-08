import os
import logging
from typing import AsyncGenerator, List
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import SQLModel

from app.errors import UserNotFoundError
from app.services import UserService
from app.repository import UserRepository
from app.clients import EmailClient

from app.db import engine, async_session
from app.models import User
from app.schemas import UserCreate, UserRead

# 1) Configure root logger (you can tweak level, format, handlers)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

log = logging.getLogger(__name__)

async def get_redis() -> AsyncGenerator[Redis, None]:
    redis = Redis(
        host=os.getenv("REDIS_HOST"),
        port=int(os.getenv("REDIS_PORT", 6379)),
        db=int(os.getenv("REDIS_DB", 0)),
        decode_responses=True,
    )
    try:
        yield redis
    finally:
        await redis.close()

async def get_email_client() -> AsyncGenerator[EmailClient, None]:
    yield EmailClient()

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session
       
async def get_user_repo(
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(get_redis),
) -> AsyncGenerator[UserRepository, None]:
    yield UserRepository(session, redis)

async def get_user_service(
    repo: UserRepository = Depends(get_user_repo),
    email_client: EmailClient = Depends(get_email_client),
) -> AsyncGenerator[UserService, None]:
    yield UserService(repo, email_client)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create sqlite file and tables if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    yield

app = FastAPI(lifespan=lifespan)


@app.exception_handler(UserNotFoundError)
async def handle_user_not_found(request: Request, exc: UserNotFoundError):
    log.warning(f"User lookup failed for UserID {exc.user_id}")
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)}
    )


@app.post("/users", response_model=UserRead)
async def create_user(
    user_in: UserCreate,
    service: UserService = Depends(get_user_service),
):
    return await service.create_user(user_in)

@app.get("/users/{user_id}", response_model=UserRead)
async def read_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
):
    user = await service.get_user(user_id)
    return user

@app.get("/users", response_model=List[UserRead])
async def read_users(
    *,
    skip: int = 0,
    limit: int = 10,
    service: UserService = Depends(get_user_service),
):
    return await service.list_users(skip=skip, limit=limit)