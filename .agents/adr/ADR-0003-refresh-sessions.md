# 0003 • Server-side refresh sessions

Each registration or login creates a UUID session. Only its current refresh ID,
owner and absolute expiry are stored. No bearer strings are persisted. A conditional
UPDATE matches the session, owner, previous ID and expiry. RETURNING provides the
original deadline. This serializes competing rotations in the database.

A signed, unexpired refresh token from that session can still terminate the login
even if a simultaneous rotation succeeded. Repeated logout returns 204. Other
logins are unaffected. A client that loses a refresh response must sign in again.
This prevents reuse without automatically invalidating a successful competing client.
The next login or registration removes expired rows.

The previous stateless backend would accept revoked tokens. Do not roll back to
stateless workers with the same signing key. Coordinate a reviewed session reset
before any downgrade. No live credentials or databases were changed.
