"""Single-process admission control for the account routes."""

import math
import time
from collections import deque
from collections.abc import Callable
from hashlib import blake2b
from secrets import token_bytes
from threading import Lock


class Window:
    """Bounded rolling minute. Never evict active quotas to admit new keys."""

    def __init__(
        self,
        limit: int,
        capacity: int = 4096,
        clock: Callable[[], float] = time.monotonic,
    ):
        self.limit = limit
        self.capacity = capacity
        self.clock = clock
        self.lock = Lock()
        self.salt = token_bytes(32)
        self.events: dict[bytes, deque[float]] = {}
        self.expiry: deque[tuple[float, bytes]] = deque()

    def retry_after(self, identity: str) -> int:
        """Consume one slot, returning zero on admission or seconds to retry."""
        key = blake2b(identity.encode(), key=self.salt, digest_size=16).digest()
        with self.lock:
            now = self.clock()
            while self.expiry and self.expiry[0][0] <= now:
                _, expired = self.expiry.popleft()
                bucket = self.events[expired]
                bucket.popleft()
                if not bucket:
                    del self.events[expired]
            if key not in self.events:
                if len(self.events) >= self.capacity:
                    return max(1, math.ceil(self.expiry[0][0] - now))
                self.events[key] = deque()
            bucket = self.events[key]
            if len(bucket) >= self.limit:
                return max(1, math.ceil(bucket[0] - now))
            bucket.append(now + 60)
            self.expiry.append((now + 60, key))
            return 0
