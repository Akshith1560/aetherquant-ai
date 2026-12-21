# Release plan

Scores are planning estimates. Severity and payoff range from 1 (low) to 5 (high).
The product phases in SPEC.md remain separate from this operational plan.
Keep paid fallbacks off. Stop expansion until the preceding gate passes.

## Now (V1.0) • Phase 1

| Order | Pillars | Severity / payoff | Work and exit evidence |
|---|---|---|---|
| 1 | B L V | 5 / 5 | Verify backend/app/main.py probes, handled errors and CI migration checks. Keep /health during rollout. |
| 2 | N H | 5 / 5 | Before hosted accounts, implement refresh revocation, verify shared rate limits and audit restrictive CORS in backend/app. Verify expiry, logout, origin and quota behavior. |
| 3 | D R | 5 / 5 | Replay backend/alembic against disposable PostgreSQL. Restore a synthetic backup separately and compare counts and schema. Record recovery time and test rollback without touching live storage. |
| 4 | C G Q | 4 / 5 | Lock Python dependencies, resolve TestClient deprecation, add type and dependency gates to CI. Require passing tests, reviewed dependency findings and clean secret checks before certification. |
| 5 | E W K | 3 / 4 | Verify README setup under PowerShell and WSL. Recheck .devcontainer, update handoff and record exact tool versions. |
| 6 | S Y | 4 / 5 | Verify provider permissions, memory, connection and usage ceilings before hosting. Retain demo if a free no-card deployment cannot be verified. |

## Next (V1.1–V1.5) • Phases 2–3

| Order | Pillars | Severity / payoff | Work and exit evidence |
|---|---|---|---|
| 7 | A O | 4 / 5 | Split frontend/src/app/page.tsx into query state and presentation. Add cancellation, timeout and stale-data UX. Verify provider outages never select demo data. |
| 8 | F M U X | 3 / 4 | Gate 3D by device and motion settings. Test keyboard, long strings, offline and theme changes. Add screenshot baselines and Lighthouse budgets for performance 95, accessibility 98 and CLS at most 0.05. |
| 9 | Q W | 3 / 4 | Add educational glossary and history export behind flags. Test data provenance, locale formatting and empty results before enabling. |

## Future (V2.0) • Phases 4–5

| Order | Pillars | Severity / payoff | Work and exit evidence |
|---|---|---|---|
| 10 | I P | 2 / 2 | Evaluate read-only glossary tools using public material. Require grounded answers, consent and cost review before connecting a model. Keep static lessons available. |
| 11 | J T R | 4 / 4 | Add opt-in synthetic probes, aggregate latency/error counters and isolated recovery rehearsals. Verify alerts without payload logs or real user messages. |

## Horizon (∞) • Phase 6 onward

Z and Y (3 / 4). For each release choose the highest unresolved risk, measure
a baseline, implement on a scoped branch, run regression and recovery checks,
record the commit and rollback, then revisit the scores. No unattended deployments.
