import time
from uuid import UUID, uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr, Field, SecretStr
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from starlette.concurrency import run_in_threadpool

from app.core.config import Settings
from app.db.models import users
from app.db.session import engine

hasher = PasswordHasher()
dummy = hasher.hash(str(uuid4()))


class Login(BaseModel):
    email: EmailStr
    password: SecretStr = Field(min_length=10, max_length=256)


class Registration(Login):
    display_name: str = Field(min_length=1, max_length=80, pattern=r"\S")


class Refresh(BaseModel):
    refresh_token: SecretStr


class Tokens(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


def router(config: Settings) -> APIRouter:
    routes = APIRouter(prefix="/api/v1/auth", tags=["Accounts"])
    db = engine(config.database_url) if config.database_url else None
    key = config.jwt_secret

    def ready() -> None:
        if db is None or len(key.strip()) < 32:
            raise HTTPException(503, "Accounts unavailable")

    def issue(uid: UUID) -> Tokens:
        def token(kind: str, seconds: int) -> str:
            now = int(time.time())
            return jwt.encode(
                {
                    "sub": str(uid),
                    "kind": kind,
                    "iat": now,
                    "exp": now + seconds,
                    "jti": str(uuid4()),
                    "iss": "aetherquant",
                },
                key,
                algorithm="HS256",
            )

        return Tokens(
            access_token=token("access", 900), refresh_token=token("refresh", 604800)
        )

    @routes.post("/register", status_code=201)
    async def register(body: Registration) -> Tokens:
        ready()
        assert db
        uid = uuid4()
        digest = await run_in_threadpool(hasher.hash, body.password.get_secret_value())
        try:
            async with db.begin() as conn:
                await conn.execute(
                    users.insert().values(
                        id=uid,
                        email=body.email.lower(),
                        password_hash=digest,
                        display_name=body.display_name.strip(),
                    )
                )
        except IntegrityError:
            raise HTTPException(409, "Account already registered") from None
        return issue(uid)

    @routes.post("/login")
    async def login(body: Login) -> Tokens:
        ready()
        assert db
        async with db.connect() as conn:
            user = (
                await conn.execute(
                    select(users).where(users.c.email == body.email.lower())
                )
            ).first()
        try:
            await run_in_threadpool(
                hasher.verify,
                user.password_hash if user else dummy,
                body.password.get_secret_value(),
            )
        except VerifyMismatchError:
            raise HTTPException(401, "Invalid credentials") from None
        if user is None:
            raise HTTPException(401, "Invalid credentials")
        return issue(user.id)

    @routes.post("/refresh")
    async def refresh(body: Refresh) -> Tokens:
        ready()
        assert db
        try:
            data = jwt.decode(
                body.refresh_token.get_secret_value(),
                key,
                algorithms=["HS256"],
                issuer="aetherquant",
                options={"require": ["exp", "iat", "sub", "kind"]},
            )
            if data["kind"] != "refresh":
                raise ValueError
            uid = UUID(data["sub"])
        except (jwt.InvalidTokenError, ValueError):
            raise HTTPException(401, "Invalid refresh token") from None
        async with db.connect() as conn:
            if not await conn.scalar(select(users.c.id).where(users.c.id == uid)):
                raise HTTPException(401, "Invalid refresh token")
        return issue(uid)

    return routes
