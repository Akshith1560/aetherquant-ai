# Current architecture

HTTP client → FastAPI CORS middleware → GET /health → typed JSON response.

backend/app/core/config.py reads CORS_ORIGINS as a JSON array.
backend/tests/test_api.py exercises the application in process.
Compose optionally provisions PostgreSQL 16 and Redis on an internal network.
Frontend, persistence and service directories reserve the paths in SPEC.md §2.

Account routes → Argon2 worker threads + async SQLAlchemy Core → PostgreSQL.
Alembic uses the direct URL when supplied. App lifespan manages Redis and a
bounded in-process TTL cache. Health remains independent of storage.

Historical endpoints → 60-second cache → yfinance worker thread → validated daily records.
Analysis reads the same records and computes a snapshot with pandas and ta.

frontend/src/app/page.tsx → lib/market.ts → FastAPI daily history endpoint.
Zod validates daily records. Without configuration, the demo uses a separate
fictional universe. The 3D module loads after hydration on compatible displays.
