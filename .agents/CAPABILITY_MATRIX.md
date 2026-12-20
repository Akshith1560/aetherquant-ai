# Capability routing

Inventory is a session snapshot. A listed integration does not imply account access.
Keep unrelated personal connector names and private skill inventories outside public Git.

| Surface | Use | Evidence or fallback |
|---|---|---|
| GitHub and git | History, scoped pushes and CI | Authenticated gh and git available. Main stays unchanged. |
| Vercel connector and deployments-cicd | Preview state | Read-only status check. No production action. |
| Shell, Python, Alembic, Ruff | API, migration and schema checks | Local SQLite and CI. PostgreSQL requires separate certification. |
| Playwright, Axe, Chromium | UI and accessibility | Frontend CI. Native Windows checks remain open. |
| Docker Compose | Container readiness | Hosted CI avoids the local disk constraint. |
| Skills registry | Match workflows to tasks | 223 runtime entries at discovery, four local document built-ins. verify-api added in this branch. |
| Context7, Figma, Supabase, Cloudflare, Railway | Optional documentation, design and hosting | Available as tools, unused. No replacement provider selected. |
| Render, Neon, Upstash, Datadog, Resend | No dedicated connector detected | Use local services and omit external notifications. No new credentials required. |

For local optional services copy .env.example privately, follow README and use
`docker compose --profile storage up --build`. For future provider setup use
DATABASE_URL, DIRECT_DATABASE_URL and REDIS_URL from the provider dashboard in
a secret store. Do not guess MCP URLs or put provider credentials in this file.
