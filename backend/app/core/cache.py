from cachetools import TTLCache
from redis.asyncio import Redis
from redis.exceptions import RedisError


class Cache:
    """Short-lived string cache for public data only."""

    def __init__(self, url: str, ttl: int = 60) -> None:
        self.local: TTLCache[str, str] = TTLCache(maxsize=512, ttl=ttl)
        self.ttl = ttl
        self.remote = (
            Redis.from_url(
                url, decode_responses=True, socket_connect_timeout=1, socket_timeout=1
            )
            if url
            else None
        )

    async def get(self, key: str) -> str | None:
        if self.remote:
            try:
                return await self.remote.get(key)
            except RedisError:
                pass
        return self.local.get(key)

    async def set(self, key: str, value: str) -> None:
        self.local[key] = value
        if self.remote:
            try:
                await self.remote.set(key, value, ex=self.ttl)
            except RedisError:
                pass

    async def close(self) -> None:
        if self.remote:
            await self.remote.aclose()
