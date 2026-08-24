"""Topic-based contact routing for human referral on "I don't know" answers.

Matches keywords in the user's question to a specific office contact,
falling back to a default general contact.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import ContactRouting


async def find_contact(question: str, db: AsyncSession) -> dict:
    """
    Find the best-matching contact for a given question.

    Simple keyword matching against contact_routing table.
    Falls back to the 'default' topic entry if no keyword matches.
    """
    result = await db.execute(select(ContactRouting))
    routes = result.scalars().all()

    question_lower = question.lower()
    default_contact = None

    for route in routes:
        keyword = route.topic_keyword.lower()
        if keyword == "default":
            default_contact = {
                "office_name": route.office_name,
                "contact_info": route.contact_info,
                "topic": "General",
            }
            continue

        # Check if the keyword appears in the question
        if keyword in question_lower:
            return {
                "office_name": route.office_name,
                "contact_info": route.contact_info,
                "topic": route.topic_keyword.title(),
            }

    # Fallback to default
    if default_contact:
        return default_contact

    # Ultimate fallback if no routing data exists
    return {
        "office_name": "General Benefits Office",
        "contact_info": "Call (555) 100-2000 or visit Room 101",
        "topic": "General",
    }
