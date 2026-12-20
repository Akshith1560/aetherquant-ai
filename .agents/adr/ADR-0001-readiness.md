# 0001 • Separate process and account readiness

Accepted for the hardening branch. A process restart cannot repair an unmigrated
database. Keep liveness independent, require the account schema only when configured
and bound the check to two seconds. A zero-row query checks mapped columns without
reading user data. Redis has a local fallback and Yahoo outages affect only data routes.
Each probe can open a connection. Use a modest probe cadence and review connection
limits before deployment. Revert the branch and point checks at /health to roll back.
