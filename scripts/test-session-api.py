"""Launch a throwaway account API for the browser suite only."""

import os
import secrets
from pathlib import Path
from tempfile import TemporaryDirectory

import uvicorn
from alembic import command
from alembic.config import Config

if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parents[1] / "backend")
    with TemporaryDirectory() as temp:
        os.environ.update(
            DATABASE_URL=f"sqlite+aiosqlite:///{temp}/browser.db",
            DIRECT_DATABASE_URL="",
            REDIS_URL="",
            JWT_SECRET=secrets.token_hex(48),
            AUTH_IP_PER_MINUTE="120",
            AUTH_IDENTITY_PER_MINUTE="8",
        )
        command.upgrade(Config("alembic.ini"), "head")
        uvicorn.run("app.main:app", host="127.0.0.1", port=8123, access_log=False)
