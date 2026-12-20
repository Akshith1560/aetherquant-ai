# Current architecture

HTTP client → FastAPI CORS middleware → GET /health → typed JSON response.

backend/app/core/config.py reads CORS_ORIGINS as a JSON array.
backend/tests/test_api.py exercises the application in process.
Compose optionally provisions PostgreSQL 16 and Redis on an internal network.
Frontend, persistence and service directories reserve the paths in SPEC.md §2.
