from typing import AsyncGenerator, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import SQLModel, select

from fastapi import FastAPI, Depends, HTTPException
from db import engine, async_session
from models import User
from schemas import UserCreate, UserRead

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session

app = FastAPI()

@app.on_event("startup")
async def on_startup():
    # Create sqlite file and tables if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


@app.get("/users/{user_id}", response_model=UserRead)
async def read_user(
    user_id: int,
    session: AsyncSession = Depends(get_session),
):
    # 1) Execute a select to find the User by id
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.post("/users", response_model=UserRead)
async def create_user(
    user_in: UserCreate,
    session: AsyncSession = Depends(get_session),
):
    # Build a User ORM object from the create schema
    user = User.from_orm(user_in)

    # 1. Add the new User
    session.add(user)
    # 2. Commit so it’s written to the DB
    await session.commit()
    # 3. Refresh to load defaults (e.g. id, created_at)
    await session.refresh(user)
    # 4. Return the instance
    return user


@app.get("/users", response_model=List[UserRead])
async def read_users(
    *,
    skip: int = 0,
    limit: int = 10,
    session: AsyncSession = Depends(get_session),
):
    """
    List users with pagination.
    - skip: how many records to skip (offset)
    - limit: max records to return
    """
    result = await session.execute(
        select(User).offset(skip).limit(limit)
    )
    users = result.scalars().all()
    return users
