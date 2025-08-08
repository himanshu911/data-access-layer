import logging
from typing import List, Optional

from app.repository import UserRepository
from app.schemas import UserCreate
from app.models import User
from app.clients import EmailClient

log = logging.getLogger(__name__)

class UserService:
    def __init__(self, repo: UserRepository, email_client: EmailClient):
        self.repo = repo
        self.email_client = email_client

    async def create_user(self, user_in: UserCreate) -> User:
        log.info("Service: creating user", extra={"email": user_in.email})
        user = await self.repo.create(user_in)
        log.info("Service: sending welcome email", extra={"user_id": user.id})
        await self.email_client.send_welcome_email(user.email, user.name)
        return user

    async def get_user(self, user_id: int) -> Optional[User]:
        log.info("Service: retrieving user", extra={"user_id": user_id})
        return await self.repo.get(user_id)

    async def list_users(self, skip: int = 0, limit: int = 10) -> List[User]:
        log.info("Service: listing users", extra={"skip": skip, "limit": limit})
        return await self.repo.list(skip, limit)
