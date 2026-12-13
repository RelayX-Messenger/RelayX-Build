from sqlalchemy.future import select

from database.db import async_session
from database.models import User
from events.models.db_errors import UserRecordNotFound


async def add_user(onion : str, display_name :str)-> None:
    """
    Add a record of a User / Contact to the Database.
    """
    async with async_session() as session:
        async with session.begin():
            user = User(onion=onion,display_name=display_name)
            session.add(user)


async def get_user(onion :str)-> User:
    """
    Return the '`User`' class (filtered by '`onion`') from the Database.

    Raises:
    -------
    UserRecordNotFound: If the record of the requested user was not found in the DB.
    """
    async with async_session() as session:
        result = await session.execute(select(User).where(User.onion == onion))
        user = result.scalar_one_or_none()

        if not user:
            raise UserRecordNotFound

        return user

 
async def get_username(user_onion : str) -> str:
    """
    Fetch the username associated with '`user_onion`'.

    Raises:
    -------
    - UserRecordNotFound: If the record of the requested user was not found in the DB.
    """
    try:
        user_record = await get_user(user_onion)
    except UserRecordNotFound:
        raise

    recipient_username = user_record.display_name
    return recipient_username


async def set_block_status(onion : str, blocked_status : bool)-> None:
    """
    Updates '`User.blocked`' to '`blocked_status`' filtered by '`onion`'.

    Raises:
    - UserRecordNotFound: If the record of the requested user was not found in the DB. 
    """
    async with async_session() as session:
        async with session.begin():
            result = await session.execute(select(User).where(User.onion == onion))
            user = result.scalar_one_or_none()
            if not user:
                raise UserRecordNotFound
            
            user.blocked = blocked_status


async def fetch_blocked_contacts() -> set[User]:
    async with async_session() as session:
        result = await session.execute(select(User).where(User.blocked.is_(True)))
        return set(result.scalars().all())


async def fetch_contacts(user_onion: str) -> list[dict[str, str]]:
    blocked_contacts = await fetch_blocked_contacts()
    async with async_session() as session:
        result = await session.execute(
            select(User).where(
                User.onion != user_onion, ~User.onion.in_(blocked_contacts)
            )
        )
        users = result.scalars().all()
        return [
            {   
                "display_name" : user.display_name,
                "username" : user.onion,
            }
            for user in users
        ]
    