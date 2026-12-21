# Current checkpoint • Antigravity 01

Start with [ANTIGRAVITY_HANDOFF.md](../ANTIGRAVITY_HANDOFF.md).
Resume from hardening/api-readiness. For an immutable checkpoint use the
antigravity-01 tag. Main baseline 0d6ba0e is behind this branch.

a1bc04f implements session rotation and logout. SQLite and PostgreSQL checks
passed with migration head 83af72b103ac. See ADR-0003. No live migration,
merge or production deployment performed. Review CI for the handoff commit.

Next, build the guest-compatible browser session client with safe refresh
handling and independent session tests. Distributed quotas, synthetic backup
restore, Windows parity, hosted API and release certification remain open.
