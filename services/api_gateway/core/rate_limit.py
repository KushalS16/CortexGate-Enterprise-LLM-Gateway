import redis.asyncio as redis
import time
from fastapi import Depends, HTTPException, status
from services.api_gateway.config import settings

redis_client = None

async def init_redis():
    global redis_client
    redis_client = redis.from_url(settings.REDIS_URL)
    return redis_client

async def rate_limit(key: str, limit: int, window: int):
    global redis_client
    if redis_client is None:
        await init_redis()
    
    now = time.time()
    window_start = now - window
    
    pipe = redis_client.pipeline(transaction=True)
    pipe.zremrangebyscore(key, 0, window_start)
    pipe.zadd(key, {str(now): now})
    pipe.zcard(key)
    pipe.expire(key, window)
    
    await pipe.execute()
    
    current_count = await redis_client.zcard(key)
    if current_count > limit:
        raise HTTPException(status_code=429, detail=f"Rate limit exceeded: {current_count}/{limit}")
