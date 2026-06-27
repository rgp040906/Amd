"""
SentinelAI — Auth Service Layer
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from backend.src.auth.models import User
from backend.src.auth.schemas import UserRegister
from backend.src.core.security import hash_password, verify_password, create_access_token


async def create_user(db: AsyncSession, data: UserRegister) -> User:
    """Create a new user account.

    Raises:
        ValueError: If email or username already exists.
    """
    # Check if email exists
    result = await db.execute(select(User).where(User.email == data.email))
    if result.scalar_one_or_none():
        raise ValueError("Email already registered")

    # Check if username exists
    result = await db.execute(select(User).where(User.username == data.username))
    if result.scalar_one_or_none():
        raise ValueError("Username already taken")

    user = User(
        email=data.email,
        username=data.username,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
        role="analyst",
        is_active=True,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return user


async def authenticate_user(
    db: AsyncSession, email: str, password: str
) -> Optional[User]:
    """Authenticate a user by email and password.

    Returns:
        The authenticated User, or None if credentials are invalid.
    """
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if user is None or not verify_password(password, user.hashed_password):
        return None

    return user


def generate_token(user: User) -> str:
    """Generate a JWT access token for the given user."""
    return create_access_token(data={"sub": str(user.id), "role": user.role})
