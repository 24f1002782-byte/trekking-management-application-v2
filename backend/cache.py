import json
import redis
from config import Config

TREK_LIST_KEY = "treks:visible"
_client = None


def get_client():
    global _client
    if _client is None:
        _client = redis.Redis.from_url(Config.CACHE_REDIS_URL, decode_responses=True,
                                       socket_connect_timeout=1, socket_timeout=1)
    return _client


def get_or_set(key, loader, ttl=None):
    """
    Returns (data, state).
      HIT    -> data came from Redis (fast)
      MISS   -> data came from the database and is now saved in Redis
      BYPASS -> Redis is not running, so the database was used
    The saved data expires after CACHE_TTL_SECONDS (cache expiry).
    """
    ttl = ttl or Config.CACHE_TTL_SECONDS
    try:
        cached = get_client().get(key)
        if cached is not None:
            return json.loads(cached), "HIT"
    except redis.RedisError:
        return loader(), "BYPASS"

    data = loader()
    try:
        get_client().setex(key, ttl, json.dumps(data))
    except redis.RedisError:
        pass
    return data, "MISS"


def clear_trek_cache():
    """Called whenever a trek or its slots change (cache refresh policy)."""
    try:
        get_client().delete(TREK_LIST_KEY)
    except redis.RedisError:
        pass
