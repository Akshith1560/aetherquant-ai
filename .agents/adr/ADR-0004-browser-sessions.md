# 0004 • Optional same-origin browser accounts

Keep the guest demo independent. A server-only FastAPI origin enables account
actions through a same-origin Next route. Only a profile reaches browser JavaScript.
HttpOnly cookies carry tokens. Reject cross-origin requests, require a custom
header and JSON, and disable upstream redirects and response caching.

A Web Lock serializes renewal across supporting tabs. BroadcastChannel carries a
change signal without private data. Browsers lacking these APIs may need another
sign-in after simultaneous renewals. The server's atomic check remains authoritative.
Profile access checks the session row, including after logout. A future authenticated
endpoint must check the same session before returning private data.

Disable the integration by unsetting AQ_ACCOUNT_API and restarting the frontend.
This does not revoke existing server sessions. No schema change is needed.
