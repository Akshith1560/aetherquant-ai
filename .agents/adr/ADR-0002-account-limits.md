# 0002 • Bound account requests on a single API worker

A rolling 60-second window avoids a burst at a fixed minute boundary. Protect
the IP check and per-identity check independently. Keep only a keyed digest and
expiration times in memory. An atomic check and reservation prevents concurrent
oversubscription. Limit active keys and reject new ones at capacity.

This protects a single process without requiring a paid or network dependency.
It cannot enforce a global quota after a restart or across replicas. Shared IPs
can experience false positives, and targeted attempts can temporarily block a
legitimate user. Before scaling, require a trusted ingress and atomic shared
counters. Tune quotas with aggregate measurements. Roll back by reverting this
branch before release. No durable schema or production secrets changed.
