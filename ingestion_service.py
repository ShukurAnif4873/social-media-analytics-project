import os, json, uuid
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from redis import Redis
from schemas import PostInput, BulkPostInput
from database import initialize_database

STREAM = os.getenv("REDIS_STREAM", "social_posts_stream")
redis_client = Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"),
                              decode_responses=True)
app = FastAPI(title="Social Analytics - MongoDB Edition", version="2.0.0")

@app.on_event("startup")
def startup():
    initialize_database()
    redis_client.ping()

def publish(post: PostInput):
    payload = post.model_dump(mode="json")
    payload["post_id"] = str(uuid.uuid4())
    payload["ingested_at"] = datetime.now(timezone.utc).isoformat()
    stream_id = redis_client.xadd(STREAM, {"payload": json.dumps(payload)})
    return {"post_id": payload["post_id"], "stream_id": stream_id}

@app.get("/health")
def health():
    return {"status": "healthy", "redis": bool(redis_client.ping())}

@app.post("/api/v1/ingest", status_code=202)
def ingest_one(post: PostInput):
    try:
        return {"status": "QUEUED", **publish(post)}
    except Exception as exc:
        raise HTTPException(503, f"Ingestion failed: {exc}")

@app.post("/api/v1/ingest/bulk", status_code=202)
def ingest_bulk(batch: BulkPostInput):
    accepted, errors = [], []
    for index, post in enumerate(batch.posts):
        try:
            accepted.append(publish(post))
        except Exception as exc:
            errors.append({"index": index, "error": str(exc)})
    return {"status": "QUEUED" if accepted else "FAILED",
            "received": len(batch.posts), "accepted": len(accepted),
            "failed": len(errors), "items": accepted, "errors": errors}
