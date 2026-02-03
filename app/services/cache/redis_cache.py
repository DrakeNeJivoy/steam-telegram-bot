import json
import redis.asyncio as redis


class RedisCache:

    def __init__(self, url):
        self.redis = redis.from_url(url, decode_responses=True)

    async def ping(self):
        if await self.redis.ping():
            print("CACHE OK")
        else:
            print("CACHE NOT OK")

    async def get(self, key):
        data = await self.redis.get(key)
        if data:
            return json.loads(data)

    async def set(self, key, value, ttl=3600):
        await self.redis.setex(key, ttl, json.dumps(value))

    async def delete(self, key):
        await self.redis.delete(key)
