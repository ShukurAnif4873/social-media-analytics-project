import os
from pymongo import MongoClient, ASCENDING, DESCENDING

client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"),
                     serverSelectionTimeoutMS=5000)
db = client[os.getenv("MONGO_DB", "social_analytics")]
posts = db["posts"]
analytics = db["analytics"]
trend_metrics = db["trend_metrics"]

def initialize_database():
    client.admin.command("ping")
    posts.create_index([("post_id", ASCENDING)], unique=True)
    posts.create_index([("timestamp", DESCENDING)])
    analytics.create_index([("post_id", ASCENDING)], unique=True)
    analytics.create_index([("sentiment", ASCENDING)])
    trend_metrics.create_index([("keyword", ASCENDING)], unique=True)
