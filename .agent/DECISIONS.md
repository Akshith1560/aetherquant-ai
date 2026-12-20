# Decisions

- Preserve the supplied roadmap in SPEC.md. Track actual capabilities separately.
- Keep liveness independent of database availability. Add readiness when storage is connected.
- Make storage opt-in so the initial API runs without credentials.
- Reserve future directories with .gitkeep and add modules as they become functional.

- Split the nine schema groups into eleven tables to normalize items and notifications.
- Use psycopg async with NullPool for external pooling. Use SQLite for offline CI.
- Use short-lived access tokens and separately typed refresh tokens.

- Use exchange-local calendar dates and adjusted prices. Keep insufficient-history metrics null and never substitute fixture data during provider outages.

- The frontend brief asks for a standalone demo. Use clearly labeled fictional symbols
  only in demo mode. Never patch missing provider responses with fictional data.
- Use a single dashboard and local bookmarks until cross-device sync is available.
