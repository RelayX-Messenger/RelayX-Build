from sqlalchemy.future import select
import os, time
from pathlib import Path

from database.db import async_session
from database.models import Tokens


def _burn_file(filepath : Path):
    """
    Helper function for file removal.
    """
    try:
        if filepath.exists():
            with open(filepath, "r+b") as f:
                _ = f.truncate(0)
                f.flush()
                os.fsync(f.fileno())
            filepath.unlink()
    except Exception:
        pass 


async def add_token(token_id: str, filepath: str)-> None:
    """
    Registers a token with the token ID '`token_id`'; at location '`filepath`' on the DB.
    """
    async with async_session() as session:
        token = Tokens(token_id = str(token_id), path=filepath)
        session.add(token)


async def burn_token(token_id: str):
    """
    Destroys the token from the disk and marks it as burned in the DB.
    """
    async with async_session() as session:
        result = await session.execute(select(Tokens).where(Tokens.token_id == token_id))
        token = result.scalar_one_or_none()

        if token is None or token.burned:
            return

        if Path(token.path).exists():
            _burn_file(Path(token.path))
            token.burned = True


async def cleanup_tokens():
    """
    Clean up expired tokens. Purges tokens exceeding their 120s lifespan.
    """
    async with async_session() as session:
        result = await session.execute(select(Tokens))
        tokens = result.scalars().all()
        now_ts = int(time.time())

        for token in tokens:
            if not now_ts - token.ts > 120:
                continue

            try:
                if token.path and os.path.exists(token.path):
                    _burn_file(Path(token.path))
            except Exception:
                pass
