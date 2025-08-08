from typing import List, Optional

from repository import UserRepository
from schemas import UserCreate
from models import User
from clients import EmailClient

class UserService:
    def __init__(self, repo: UserRepository, email_client: EmailClient):
        self.repo = repo
        self.email_client = email_client

    async def create_user(self, user_in: UserCreate) -> User:
        # 1. Create the user via the repository
        user = await self.repo.create(user_in)
        # 2. Business logic: send welcome email
        await self.email_client.send_welcome_email(user.email, user.name)
        return user

    async def get_user(self, user_id: int) -> Optional[User]:
        return await self.repo.get(user_id)

    async def list_users(self, skip: int = 0, limit: int = 10) -> List[User]:
        return await self.repo.list(skip, limit)
