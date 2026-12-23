import time
from collections.abc import Awaitable, Callable
from typing import Annotated
from uuid import UUID, uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, Depends, Header, HTTPException, Response
from pydantic import BaseModel, EmailStr, Field, SecretStr
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine
from starlette.concurrency import run_in_threadpool

from app.core.config import Settings
from app.core.rate_limit import Window
from app.db.models import sessions, users

hasher = PasswordHasher()
dummy = hasher.hash(str(uuid4()))


class Profile(BaseModel):
    display_name: str
    email: EmailStr


class SessionUser(Profile):
    id: UUID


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


def require_session(
    config: Settings, db: AsyncEngine | None
) -> Callable[..., Awaitable[SessionUser]]:
    """Shared FastAPI dependency verifying an active server-side session."""
    key = config.jwt_secret

    async def verify(authorization: str = Header(default="")) -> SessionUser:
        if db is None or len(key.strip()) < 32:
            raise HTTPException(503, "Accounts unavailable")
        invalid = HTTPException(
            401, "Sign in again", headers={"WWW-Authenticate": "Bearer"}
        )
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer":
            raise invalid
        try:
            data = jwt.decode(
                token,
                key,
                algorithms=["HS256"],
                issuer="aetherquant",
                options={"require": ["exp", "iat", "sub", "kind", "sid", "jti"]},
            )
            if data["kind"] != "access":
                raise ValueError
            uid, sid = UUID(data["sub"]), UUID(data["sid"])
        except (jwt.InvalidTokenError, ValueError, TypeError, AttributeError):
            raise invalid from None
        query = (
            select(users.c.id, users.c.display_name, users.c.email)
            .select_from(users.join(sessions))
            .where(
                users.c.id == uid,
                sessions.c.id == sid,
                sessions.c.expires_at > int(time.time()),
            )
        )
        async with db.connect() as conn:
            row = (await conn.execute(query)).first()
        if row is None:
            raise invalid
        return SessionUser(id=row.id, display_name=row.display_name, email=row.email)

    return verify


def router(config: Settings, db: AsyncEngine | None) -> APIRouter:
    routes = APIRouter(prefix="/api/v1/auth", tags=["Accounts"])
    key = config.jwt_secret
    current_user = require_session(config, db)

    identities = Window(config.auth_identity_per_minute)

    def admit(identity: str) -> None:
        wait = identities.retry_after(identity)
        if wait:
            raise HTTPException(
                429, "Too many account requests.", headers={"Retry-After": str(wait)}
            )

    def ready() -> None:
        if db is None or len(key.strip()) < 32:
            raise HTTPException(503, "Accounts unavailable")

    def issue(uid: UUID, sid: UUID, jti: UUID, expires: int) -> Tokens:
        def token(kind: str, seconds: int) -> str:
            now = int(time.time())
            return jwt.encode(
                {
                    "sub": str(uid),
                    "kind": kind,
                    "iat": now,
                    "exp": expires
                    if kind == "refresh"
                    else min(now + seconds, expires),
                    "sid": str(sid),
                    "jti": str(jti if kind == "refresh" else uuid4()),
                    "iss": "aetherquant",
                },
                key,
                algorithm="HS256",
            )

        return Tokens(
            access_token=token("access", 900), refresh_token=token("refresh", 604800)
        )

    async def start_session(conn: AsyncConnection, uid: UUID) -> Tokens:
        now = int(time.time())
        sid, jti = uuid4(), uuid4()
        expires = now + 604800
        await conn.execute(sessions.delete().where(sessions.c.expires_at <= now))
        await conn.execute(
            sessions.insert().values(
                id=sid, user_id=uid, current_jti=jti, expires_at=expires
            )
        )
        return issue(uid, sid, jti, expires)

    @routes.post("/register", status_code=201)
    async def register(body: Registration) -> Tokens:
        ready()
        admit(body.email.lower())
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
                return await start_session(conn, uid)
        except IntegrityError:
            raise HTTPException(409, "Account already registered") from None

    @routes.post("/login")
    async def login(body: Login) -> Tokens:
        ready()
        admit(body.email.lower())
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
        async with db.begin() as conn:
            return await start_session(conn, user.id)

    def claims(body: Refresh) -> tuple[UUID, UUID, UUID]:
        ready()
        try:
            data = jwt.decode(
                body.refresh_token.get_secret_value(),
                key,
                algorithms=["HS256"],
                issuer="aetherquant",
                options={"require": ["exp", "iat", "sub", "kind", "sid", "jti"]},
            )
            if data["kind"] != "refresh":
                raise ValueError
            uid, sid, jti = (UUID(data[field]) for field in ("sub", "sid", "jti"))
        except (jwt.InvalidTokenError, ValueError, TypeError, AttributeError):
            raise HTTPException(401, "Invalid refresh token") from None
        admit(str(uid))
        return uid, sid, jti

    @routes.post("/refresh")
    async def refresh(body: Refresh) -> Tokens:
        uid, sid, old = claims(body)
        assert db
        new = uuid4()
        # The compare-and-swap permits exactly one winner across API processes.
        rotate = (
            sessions.update()
            .where(
                sessions.c.id == sid,
                sessions.c.user_id == uid,
                sessions.c.current_jti == old,
                sessions.c.expires_at > int(time.time()),
            )
            .values(current_jti=new)
            .returning(sessions.c.expires_at)
        )
        async with db.begin() as conn:
            expiry = await conn.scalar(rotate)
            if expiry is None:
                raise HTTPException(401, "Invalid refresh token")
            return issue(uid, sid, new, expiry)

    @routes.post("/logout", status_code=204)
    async def logout(body: Refresh) -> Response:
        uid, sid, _ = claims(body)
        assert db
        # Also revoke a concurrent rotation of this same login.
        async with db.begin() as conn:
            await conn.execute(
                sessions.delete().where(sessions.c.id == sid, sessions.c.user_id == uid)
            )
        return Response(status_code=204)

    @routes.get("/me")
    async def profile(
        user: Annotated[SessionUser, Depends(current_user)],
    ) -> Profile:
        return Profile(display_name=user.display_name, email=user.email)

    return routes
