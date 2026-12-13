from sqlalchemy import Integer, String, Boolean, TIMESTAMP, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
import time

from database.db import Base, engine

green = "\033[0;32m"
cyan = "\033[0;36m"
reset = "\033[0m"

class User(Base):
    __tablename__: str = "users"
    onion: Mapped[str] = mapped_column(String, nullable=False, primary_key=True)
    display_name: Mapped[str] = mapped_column(String)
    blocked: Mapped[bool] = mapped_column(Boolean, default=False)
    last_seen: Mapped[TIMESTAMP] = mapped_column(TIMESTAMP, default=func.now(), onupdate=func.now())

class Message(DeclarativeBase):
    __tablename__: str = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    msg_id: Mapped[str] = mapped_column(String, nullable=False)
    sender_onion: Mapped[str] = mapped_column(String, nullable=False)
    recipient_onion: Mapped[str] = mapped_column(String, nullable=False)
    message: Mapped[str] = mapped_column(String, nullable=False)
    TIMESTAMP: Mapped[TIMESTAMP] = mapped_column(TIMESTAMP, default=func.now())
    delivered: Mapped[bool] = mapped_column(Boolean, default=False)

class Tokens(DeclarativeBase):
    __tablename__: str = "tokens"
    token_id: Mapped[str] = mapped_column(String, primary_key=True,nullable=True)
    path: Mapped[str] = mapped_column(String)
    ts: Mapped[int] = mapped_column(Integer, default=int(time.time()))
    burned: Mapped[bool] = mapped_column(Boolean, default=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print(f"{green}INFO{reset}:     [{cyan}Database{reset}] RelayX Database initialized.")