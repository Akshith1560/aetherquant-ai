# AetherQuant AI

AetherQuant AI is an educational project for exploring Indian and US markets and learning how financial models work.

**Current build** · The FastAPI backend supports account registration, login, token refresh and health checks. The database schema and Redis cache are in place. Daily historical prices and descriptive statistics are available. Learning modules and the web interface are planned.

[Development progress](.agent/PROGRESS.md) · [Architecture](.agent/ARCHITECTURE.md) · [Project brief](SPEC.md) · [Backend checks](https://github.com/Akshith1560/aetherquant-ai/actions)

## Run the API

From the repository root with Python 3.12 on Linux or macOS, run

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements-dev.txt
ruff check backend
python -m pytest backend
uvicorn app.main:app --app-dir backend
```

Open [health](http://localhost:8000/health) for the process status or
[API docs](http://localhost:8000/docs) to try the endpoint.

Alternatively run `docker compose up --build api`. To also start isolated storage services,
copy `.env.example` to `.env`, set a unique POSTGRES_PASSWORD and run
`docker compose --profile storage up --build`. Configure the API as described below.
Keep credentials out of Git.

The frontend is a directory scaffold. There are no live quotes, predictions or trading services.
For education only. This project provides no financial advice.

If your build network requires a custom certificate authority, pass a trusted CA bundle
at build time with `docker build --secret id=ca,src=/etc/ssl/certs/ca-certificates.crt -t aq-api backend`.

## Accounts and storage

For Compose, use a random hexadecimal POSTGRES_PASSWORD and replace PASSWORD in
`postgresql://postgres:PASSWORD@postgres:5432/aetherquant` with that value for DATABASE_URL.
Set REDIS_URL to `redis://redis:6379/0`. Generate JWT_SECRET separately with
`openssl rand -hex 32`. Start with `docker compose --profile storage up --build`.
The container runs migrations before serving requests. Without a database
or a JWT secret of at least 32 characters, account endpoints return 503.

For hosted environments use a Neon PostgreSQL URL with TLS, an optional
DIRECT_DATABASE_URL for migrations and an Upstash `rediss://` URL.
For manual migrations export these variables in your shell, then run
`cd backend && alembic upgrade head`.

Use /docs to register with email, display_name and password (10–256 characters).
Login takes email and password. Refresh takes refresh_token. Access tokens last
15 minutes and refresh tokens last seven days. Refresh tokens remain reusable
until expiration. Add revocation and rate limiting before public launch.

Tests default to temporary SQLite and memory. Set TEST_DATABASE_URL to a disposable
PostgreSQL database and TEST_REDIS_URL to an isolated Redis instance to exercise
the network services. Tests create tables and account records.

## Explore historical prices

With the API running, open [AAPL history](http://localhost:8000/api/v1/market/history/AAPL?range=1Y) or [TCS statistics](http://localhost:8000/api/v1/analysis/TCS.NS?range=1Y).
Both endpoints accept 1M, 3M, 6M, 1Y, 2Y and 5Y ranges. Only daily bars are supported.

Yahoo Finance supplies adjusted prices via yfinance. The latest day may be incomplete.
A null metric means the calculation needs more data or is undefined. A 503 means
the provider did not return usable data. Check the ticker and retry later.
Review provider terms and licensing before redistribution.

- Period change compares the first and last available adjusted closing prices.
- Maximum drawdown measures the largest percentage drop from an earlier closing high.
- Daily volatility is the sample standard deviation of daily percentage returns.
- Moving averages use trading sessions. SMA gives each close equal weight, while EMA gives recent closes more weight.
