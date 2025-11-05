from typing import List
import redis.asyncio as aioredis
from .config import settings
import json

redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
CHAT_KEY_PREFIX = "chat_mem:"

async def append_message(session_id: str, role: str, text: str):
    key = CHAT_KEY_PREFIX + session_id
    item = json.dumps({"role": role, "text": text})
    await redis.rpush(key, item)
    await redis.ltrim(key, -50, -1)

async def get_messages(session_id: str) -> List[dict]:
    key = CHAT_KEY_PREFIX + session_id
    raw = await redis.lrange(key, 0, -1)
    return [json.loads(r) for r in raw]
