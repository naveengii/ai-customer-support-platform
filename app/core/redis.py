import redis.asyncio as aioredis
from app.core.config import settings

redis_client = aioredis.from_url(settings.REDIS_URL)

async def get_cached_response(key:str):
    return await redis_client.get(key)

async def set_cached_response(key:str,value:str,expire:int=3600):
    await redis_client.set(key,value,ex=expire)