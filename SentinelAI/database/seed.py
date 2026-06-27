"""
SentinelAI — Database Seed Script

Creates a default admin user and sample data for development.
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.src.core.database import async_session, init_db
from backend.src.auth.models import User
from backend.src.uploads.models import Upload
from backend.src.incidents.models import Incident, Threat
from backend.src.reports.models import Report
from backend.src.chat.models import Chat, ChatMessage
from backend.src.core.security import hash_password
# pyrefly: ignore [missing-import]
from sqlalchemy import select


async def seed():
    """Seed the database with initial data."""
    await init_db()

    async with async_session() as session:
        # Check if admin already exists
        result = await session.execute(
            select(User).where(User.email == "admin@sentinelai.local")
        )
        if result.scalar_one_or_none():
            print("[OK] Admin user already exists. Skipping seed.")
            return

        # Create admin user
        admin = User(
            email="admin@sentinelai.local",
            username="admin",
            hashed_password=hash_password("admin123"),
            full_name="SentinelAI Administrator",
            role="admin",
            is_active=True,
        )
        session.add(admin)

        # Create analyst user
        analyst = User(
            email="analyst@sentinelai.local",
            username="analyst",
            hashed_password=hash_password("analyst123"),
            full_name="Security Analyst",
            role="analyst",
            is_active=True,
        )
        session.add(analyst)

        await session.commit()
        print("[SUCCESS] Database seeded successfully!")
        print("   Admin: admin@sentinelai.local / admin123")
        print("   Analyst: analyst@sentinelai.local / analyst123")


if __name__ == "__main__":
    asyncio.run(seed())
