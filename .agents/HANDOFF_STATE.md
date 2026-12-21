# Antigravity 02

Read [the dated handoff](../ANTIGRAVITY_HANDOFF.md) on hardening/api-readiness.
The browser account milestone is 93ad5bc. No new migration beyond 83af72b103ac.
Main and the guest preview remain unchanged. See ADR-0004 for browser constraints.

Next, add account-isolated watchlist synchronization with explicit guest import.
Preserve a fully independent anonymous dashboard. Verify ownership checks,
concurrent changes, offline recovery and sign-out. Never publish secrets.
