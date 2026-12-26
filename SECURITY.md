# Security Policy

## Supported Branches

| Branch | Security Support |
| --- | --- |
| `main` | Stable baseline |
| `hardening/api-readiness` | Active hardening branch |

## Reporting a Vulnerability

Please **do not** open public GitHub issues for security vulnerabilities or credential leaks.

Report vulnerabilities privately via GitHub Security Advisories (`Security` -> `Advisories` -> `Report a vulnerability`) on `Akshith1560/aetherquant-ai`.

## Security & Privacy Controls

- **Public Error Redaction**: Error responses never echo raw request bodies, query inputs, or SQL driver messages.
- **Session Security**: Passwords are hashed with Argon2; JWT access/refresh tokens use `PyJWT` (`HS256`) with strict claim validation, atomic refresh rotation, and server-side `auth_sessions` revocation.
- **Private Data Headers**: Authenticated `/api/v1/auth/` and `/api/v1/watchlist` routes return `Cache-Control: no-store`, and all responses include `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: no-referrer`.
