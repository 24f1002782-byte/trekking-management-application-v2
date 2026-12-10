"""
Shows whether Redis and Celery are working and what is stored in the Redis cache.

    python check_setup.py
"""
import redis
from config import Config


def check(name, url):
    try:
        client = redis.Redis.from_url(url, decode_responses=True, socket_connect_timeout=2)
        client.ping()
        print("[OK]   Redis reachable ->", name, url)
        return client
    except Exception as error:
        print("[FAIL] Redis NOT reachable ->", name, url, "(", error, ")")
        return None


print("=== 1. Redis ===")
check("Celery broker", Config.CELERY_BROKER_URL)
check("Celery results", Config.CELERY_RESULT_BACKEND)
cache = check("API cache", Config.CACHE_REDIS_URL)

print("\n=== 2. Cache content (database 2) ===")
if cache:
    keys = cache.keys("*")
    if not keys:
        print("Cache is empty. Login as a Trekker and open Browse Treks, then run this again.")
    for key in keys:
        value = cache.get(key) or ""
        print("key  :", key)
        print("ttl  :", cache.ttl(key), "seconds left before it expires")
        print("value:", value[:150], "..." if len(value) > 150 else "")

print("\n=== 3. Celery worker ===")
try:
    from celery_app import celery
    inspector = celery.control.inspect(timeout=3)
    workers = inspector.ping()
    if workers:
        print("[OK]   Worker is running:", list(workers.keys()))
        for name, tasks in (inspector.registered() or {}).items():
            print("       Registered tasks:", [t for t in tasks if t.startswith("tasks.")])
    else:
        print("[FAIL] No Celery worker is running. Start it (see the guide).")
except Exception as error:
    print("[FAIL] Could not check Celery:", error)

print("\n=== 4. Finished background jobs (last 5) ===")
try:
    results = redis.Redis.from_url(Config.CELERY_RESULT_BACKEND, decode_responses=True)
    for key in results.keys("celery-task-meta-*")[-5:]:
        print(results.get(key)[:200])
except Exception:
    pass
