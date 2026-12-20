# AetherQuant AI

An educational project for exploring market data and learning how financial models work.
See [the original brief](SPEC.md) for the roadmap and [progress](.agent/PROGRESS.md) for implemented features.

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
`docker compose --profile storage up --build`. The API does not yet use storage.
Keep credentials out of Git.

The frontend is a directory scaffold. There are no live quotes, predictions or trading services.
For education only. This project provides no financial advice.

If your build network requires a custom certificate authority, pass a trusted CA bundle
at build time with `docker build --secret id=ca,src=/etc/ssl/certs/ca-certificates.crt -t aq-api backend`.
