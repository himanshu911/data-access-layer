from typing import AsyncGenerator, List
from fastapi import FastAPI, Depends, HTTPException

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import SQLModel
from services import UserService
from repository import UserRepository
from clients import EmailClient

from db import engine, async_session
from models import User
from schemas import UserCreate, UserRead


async def get_email_client() -> AsyncGenerator[EmailClient, None]:
    # In future you could configure API keys here
    yield EmailClient()

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session

async def get_user_repo(
    session: AsyncSession = Depends(get_session),
) -> AsyncGenerator[UserRepository, None]:
    """
    Dependency that yields a UserRepository tied to the request session.
    """
    yield UserRepository(session)        


async def get_user_service(
    repo: UserRepository = Depends(get_user_repo),
    email_client: EmailClient = Depends(get_email_client),
) -> AsyncGenerator[UserService, None]:
    yield UserService(repo, email_client)

app = FastAPI()

@app.on_event("startup")
async def on_startup():
    # Create sqlite file and tables if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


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
    if not user:
        raise HTTPException(404, "User not found")
    return user

@app.get("/users", response_model=List[UserRead])
async def read_users(
    *,
    skip: int = 0,
    limit: int = 10,
    service: UserService = Depends(get_user_service),
):
    return await service.list_users(skip=skip, limit=limit)