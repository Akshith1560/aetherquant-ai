# AetherQuant AI

[Start here in Antigravity](ANTIGRAVITY_HANDOFF.md) · [GitHub handoff packages](https://github.com/Akshith1560/aetherquant-ai/releases/tag/antigravity-03)

AetherQuant AI is an educational project for exploring Indian and US markets and learning how financial models work.

**Current build** · The FastAPI backend supports account registration, login, token refresh and health checks. The database schema and Redis cache are in place. Daily historical prices and descriptive statistics are available. The Next.js dashboard includes search, a chart and a device-local watchlist.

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

There are no live quotes, predictions or trading services.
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
Login takes email and password. POST /api/v1/auth/refresh takes refresh_token.
Replace both tokens after success and serialize refresh attempts. A token can refresh
only once. Every login has a fixed seven-day expiry. Access tokens last at most
15 minutes. POST /api/v1/auth/logout with the same body revokes the login's
refresh capability, including any rotated successor, and returns 204. Other
logins remain active. Previously issued access tokens can remain valid until expiry.

Apply migration 83af72b103ac before upgrading. Existing users must sign in again
because previous refresh tokens have no session ID. Avoid mixed-version workers.
Verify deployment-wide limits before public launch.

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

## Web dashboard

[Open in Codespaces](https://codespaces.new/Akshith1560/aetherquant-ai) · [Deploy with Vercel](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2FAkshith1560%2Faetherquant-ai&root-directory=frontend)

Use Node 24 and pnpm from the frontend directory. Run `pnpm install --frozen-lockfile`
then `pnpm dev`. The default demo uses fictional companies and generated prices.
Use Ctrl+K or Command+K to search, bookmark a symbol to save it on this device,
and expand Daily data for the accessible table.

For historical provider data, set NEXT_PUBLIC_DEMO_MODE=false and NEXT_PUBLIC_API_URL
to the FastAPI origin in frontend/.env.local before building. Include the web origin
in the API's CORS_ORIGINS JSON array. Set the Vercel root directory to frontend.
Provider errors do not substitute demo data. Public variables must never contain credentials.

Run `pnpm typecheck && pnpm lint && pnpm build`, install Chromium with
`pnpm exec playwright install chromium`, then run `pnpm test`.

## API operations

Use /healthz or /health for process liveness and /readyz for routing.
Guest mode needs no database. With DATABASE_URL set, readiness requires a JWT_SECRET
of at least 32 nonblank-trimmed characters and successful zero-row queries on users and auth_sessions
within two seconds. It does not verify writes, Redis, or the external market provider.

Handled errors now return code, message, request_id and details. Clients using
the previous detail field should migrate to message. Validation responses omit
submitted values. Use the X-Request-ID header to correlate responses.
The container disables Uvicorn access logs. Do not log request bodies or query strings.
See [.agents/HANDOFF_STATE.md](.agents/HANDOFF_STATE.md) for release status.

## Account request limits

Each API process allows 30 POST requests per client IP in a rolling minute across
the account routes, including invalid submissions. Registration and login share
eight attempts per normalized email. Refresh allows eight per verified user ID.
Successful requests count too. Adjust AUTH_IP_PER_MINUTE (1–120) and
AUTH_IDENTITY_PER_MINUTE (1–60) before startup. On HTTP 429 wait at least the
number of seconds in Retry-After. Health probes and CORS preflights are exempt.

These counters reset on restart. Each window tracks at most 4,096 identities.
At capacity, new identities must wait for space. Configure trusted proxy addresses
explicitly and verify the client IP at deployment. Shared networks can share a quota.
Multiple workers or replicas require a shared limiter before these limits can
be relied on across the service.

On Linux or WSL with the backend development environment active, run
`PATH="$(pg_config --bindir):$PATH" scripts/check-postgres.sh` as a non-root user.
It initializes a temporary PostgreSQL cluster on a private Unix socket, checks
migrations and account tests, then removes only its own temporary cluster.

## Optional browser accounts

Leave AQ_ACCOUNT_API unset for the original guest dashboard. To enable the
account button, run the API with a migrated development database and JWT_SECRET,
set `AQ_ACCOUNT_API=http://127.0.0.1:8000` in frontend/.env.local and restart Next.
This server-only setting is independent of the historical data selector.
Use HTTPS for both origins outside loopback. Never expose the signing key to Next.

Next handles browser requests at POST /api/session. FastAPI validates the current
login on GET /api/v1/auth/me. Cookies are HttpOnly, SameSite Strict and scoped
to /api/session. Account state is checked at page load and when tabs become visible.
Guest and demo bookmarks stay local. Provider mode supports account watchlists with explicit device import.
If the API is unreachable during logout, Next can clear the browser cookies but
cannot guarantee remote revocation. A failure reaching Next itself requires retrying.
A shared application proxy can cause users to share an upstream IP quota.
Review trusted ingress and distributed rate limits before public account use.

With the backend development virtual environment active, from frontend run
`pnpm build` and `TEST_ACCOUNTS=1 pnpm test` after installing Chromium.
This starts a private SQLite database, FastAPI on 127.0.0.1:8123 and Next on
localhost:3000. No production credentials are required.

## Learning and reference tools

Visit /academy for six lessons, 18 questions and 60 definitions. Completion and
XP are local to the browser. The service worker stores public page shells and
static assets only. Check the chart for range-specific CSV export and historical
one-step errors for three reference methods. The lab requires more observations
than the selected window. It produces no forward predictions.

Provider mode adds a curated India and US directory at /api/v1/market/search
and on-demand company facts at /api/v1/market/facts/{ticker}. Missing observations
are shown as unavailable. These snapshots are independent of the selected range.
Use backend/requirements.lock for the tested Python 3.12 Linux runtime versions.
The PostgreSQL test script now verifies synthetic backup restoration separately.
