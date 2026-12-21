# AetherQuant AI • Profile D

The Next.js browser client validates daily bars with Zod. It either generates
labeled fictional demo data or reads the configured FastAPI origin over HTTP.
The two watchlists are separate and local. Browser accounts are optional and do not synchronize watchlists.

FastAPI issues request IDs, applies an origin allowlist, and returns structured
handled errors. History uses a Redis cache with local fallback and a yfinance
worker thread. Analysis consumes the same bars. Account routes use Argon2,
signed tokens and SQLAlchemy with NullPool. Alembic migrates before container
startup. Readiness shares the account engine and reads zero user rows.

Vercel hosts a demo preview. PostgreSQL and Redis are optional in Compose.
No hosted API, production restore target or external telemetry is verified.
Earlier build notes remain in .agent and agent-docs. This directory tracks releases.

Account POST requests pass through CORS and a per-client rolling limit before
body validation. Account handlers then enforce a separate identity limit before
database work. Refresh uses the verified token subject. The windows are process-local.

Registration and login insert auth_sessions records. An atomic conditional
update rotates each refresh ID once. Logout deletes the corresponding session.
See ADR-0003 for expiry and rollback constraints. Next proxies browser accounts when AQ_ACCOUNT_API is set. See ADR-0004.
