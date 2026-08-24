"""Seed data — admin user and contact routing entries."""

import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import hash_password
from app.models import AdminUser, ContactRouting

logger = logging.getLogger(__name__)


async def seed_all(db: AsyncSession) -> None:
    """Seed admin user and contact routing if they don't exist."""
    await seed_admin_user(db)
    await seed_contact_routing(db)
    await db.commit()


async def seed_admin_user(db: AsyncSession) -> None:
    """Create default admin user if none exists."""
    result = await db.execute(select(AdminUser).limit(1))
    if result.scalar_one_or_none() is not None:
        return

    admin = AdminUser(
        username="admin",
        password_hash=hash_password("admin123"),
        role="admin",
    )
    db.add(admin)
    logger.info("Seeded admin user: admin / admin123")


async def seed_contact_routing(db: AsyncSession) -> None:
    """Create default contact routing entries if none exist."""
    result = await db.execute(select(ContactRouting).limit(1))
    if result.scalar_one_or_none() is not None:
        return

    routes = [
        ContactRouting(
            topic_keyword="eligib",
            office_name="Eligibility Unit",
            contact_info="Call ext. 204 or visit Room 210, Mon–Fri 8am–5pm",
        ),
        ContactRouting(
            topic_keyword="income",
            office_name="Financial Assessment Office",
            contact_info="Call ext. 301 or email finance@county.gov",
        ),
        ContactRouting(
            topic_keyword="appeal",
            office_name="Appeals Office",
            contact_info="Call ext. 450 or submit Form AP-100 at Room 305",
        ),
        ContactRouting(
            topic_keyword="renewal",
            office_name="Renewal Processing Unit",
            contact_info="Call ext. 215 or visit the Self-Service Kiosk in Lobby B",
        ),
        ContactRouting(
            topic_keyword="document",
            office_name="Document Intake Office",
            contact_info="Call ext. 120 or drop off at Room 105, 8am–4pm",
        ),
        ContactRouting(
            topic_keyword="housing",
            office_name="Housing Assistance Division",
            contact_info="Call ext. 340 or visit Room 401",
        ),
        ContactRouting(
            topic_keyword="medical",
            office_name="Health Benefits Office",
            contact_info="Call ext. 260 or email health@county.gov",
        ),
        ContactRouting(
            topic_keyword="food",
            office_name="Nutrition Assistance Program (SNAP)",
            contact_info="Call ext. 180 or visit Room 112",
        ),
        ContactRouting(
            topic_keyword="default",
            office_name="General Benefits Office",
            contact_info="Call (555) 100-2000 or visit Room 101, Mon–Fri 8am–5pm",
        ),
    ]

    for route in routes:
        db.add(route)

    logger.info("Seeded %d contact routing entries", len(routes))
