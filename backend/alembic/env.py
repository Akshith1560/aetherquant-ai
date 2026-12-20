import asyncio

from sqlalchemy import Connection

from alembic import context
from app.core.config import Settings
from app.db.models import metadata
from app.db.session import engine


def migrate(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run() -> None:
    config = Settings()
    db = engine(config.direct_database_url or config.database_url)
    async with db.connect() as connection:
        await connection.run_sync(migrate)
    await db.dispose()


asyncio.run(run())
