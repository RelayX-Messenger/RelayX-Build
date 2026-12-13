from sqlalchemy.future import select

from database.db import async_session
from database.models import Message
from keygen.db_encryptdecrypt import db_encrypt, db_decrypt
from RelayX.utils.keyring_manager import keyring_load_key
from src.events.models.db_errors import MessageRecordNotFound


key = keyring_load_key()


async def add_message(
    sender_onion : str,
    recipient_onion : str,
    message : str,
    msg_id : str
)-> None:
    """
    Add a message under the conversation between '`sender_onion`' and '`receiver_onion`'.
    """
    async with async_session() as session:
        async with session.begin():
            encrypted_message = db_encrypt(message)
            msg = Message(
                msg_id = str(msg_id),
                sender_onion = sender_onion,
                recipient_onion = recipient_onion,
                message = encrypted_message
            )
            session.add(msg)


async def mark_delivered(msg_id: str)-> None:
    """
    Mark the message with the message ID '`msg_id`' as delivered.

    Raises:
    -------
    - MessageRecordNotFound: If the record of the requested message was not found in the DB.
    """
    async with async_session() as session:
        result = await session.execute(select(Message).where(Message.msg_id == msg_id))
        message = result.scalar_one_or_none()

        if not message:
            raise MessageRecordNotFound

        message.delivered = True


async def fetch_undelivered(recipient_onion : str):
    async with async_session() as session:
        query = select(Message).where(
            Message.recipient_onion == recipient_onion,
            Message.delivered == False
        ).order_by(Message.id.desc())

        result = await session.execute(query)
        messages = result.scalars().all()
        return [
        {
            "from" : m.sender_onion,
            "to" : m.recipient_onion,
            "msg" : db_decrypt(m.message).decode(),
            "timestamp" : m.TIMESTAMP,
            "msg_id" : m.msg_id
        }
        for m in messages
    ]

async def fetch_by_id(msg_id : str) -> dict[str, str | bytes]:
    """
    Fetches a single message from the DB by UUID (msg_id)

    Raises:
    -------
    - MessageRecordNotFound: If the record of the requested message was not found in the DB.
    """
    async with async_session() as session:
        result = await session.execute(select(Message).where(Message.msg_id == msg_id))
        message = result.scalar_one_or_none()

        if not message:
            raise MessageRecordNotFound
        
        decrypted_text = db_decrypt(message.message)
        print(decrypted_text)

        return {
            "sender" : message.sender_onion,
            "recipient" : message.recipient_onion,
            "msg" : decrypted_text
        }


async def delete_message(msg_id : str) -> None:
    """
    Deletes the message with the message ID '`msg_id`'.

    Raises:
    -------
    - MessageRecordNotFound: If the record of the requested message was not found in the DB.
    """
    async with async_session() as session:
        async with session.begin():
            result = await session.execute(select(Message).where(Message.msg_id == msg_id))
            message = result.scalar_one_or_none()

            if not message:
                raise MessageRecordNotFound

            await session.delete(message)


async def chat_history_load(user1 : str, user2 : str, before_ts: int | None = None,limit : int = 200)-> list[dict]:
    """
    Loads the conversation history between '`user1`' & '`user2`'.

    Note: Parameters '`user1`' and '`user2`' should be .onion addresses.
    """
    async with async_session() as session:
        query = select(Message).where(
            (
                ((Message.sender_onion == user1) & (Message.recipient_onion == user2)) | 
                ((Message.sender_onion == user2) & (Message.recipient_onion == user1))
            )
        )
        if before_ts is not None:
            query = query.where(Message.TIMESTAMP < before_ts)
            query  = (query.order_by((Message.TIMESTAMP).asc()).limit(limit))

        result = await session.execute(query)
        messages = result.scalars().all()
    return [
        {
            "from" : m.sender_onion,
            "to" : m.recipient_onion,
            "msg" : db_decrypt(m.message),
            "timestamp" : m.TIMESTAMP,
            "msg_id" : m.msg_id
        }
        for m in messages
    ]
    
