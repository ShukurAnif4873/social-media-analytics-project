import os, json, time, socket
from datetime import datetime, timezone
from redis import Redis
from database import posts, analytics, initialize_database
from sentiment import analyze_text

STREAM = os.getenv("REDIS_STREAM", "social_posts_stream")
GROUP = os.getenv("REDIS_GROUP", "social_analytics_workers")
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "50"))
BLOCK_MS = int(os.getenv("BLOCK_MS", "5000"))
CONSUMER = f"{socket.gethostname()}-{os.getpid()}"
r = Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"),
                   decode_responses=True)

def ensure_group():
    try:
        r.xgroup_create(STREAM, GROUP, id="0", mkstream=True)
    except Exception as exc:
        if "BUSYGROUP" not in str(exc):
            raise

def process(payload):
    post_id = payload["post_id"]
    result = analyze_text(payload["content"])
    post_doc = dict(payload)
    post_doc["timestamp"] = datetime.fromisoformat(payload["timestamp"])
    post_doc["processed_at"] = datetime.now(timezone.utc)
    analytics_doc = {"post_id": post_id, **result,
                     "processed_at": datetime.now(timezone.utc)}
    posts.update_one({"post_id": post_id}, {"$setOnInsert": post_doc}, upsert=True)
    analytics.update_one({"post_id": post_id},
                         {"$setOnInsert": analytics_doc}, upsert=True)

def run():
    initialize_database()
    ensure_group()
    print(f"[WORKER] {CONSUMER} listening")
    while True:
        batches = r.xreadgroup(GROUP, CONSUMER, {STREAM: ">"}, count=BATCH_SIZE,
                               block=BLOCK_MS)
        for _, messages in batches:
            for message_id, fields in messages:
                try:
                    process(json.loads(fields["payload"]))
                    r.xack(STREAM, GROUP, message_id)
                    print(f"[PROCESSED] {message_id}")
                except Exception as exc:
                    print(f"[ERROR] {message_id}: {exc} (left pending for recovery)")
        time.sleep(0.05)

if __name__ == "__main__":
    run()
