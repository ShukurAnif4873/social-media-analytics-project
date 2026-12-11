from collections import Counter, defaultdict
from datetime import datetime, timezone
from sklearn.linear_model import Ridge
import numpy as np
from database import analytics, trend_metrics

def compute_trends(limit=20):
    counts, sentiments = Counter(), defaultdict(list)
    for row in analytics.find({}, {"keywords": 1, "compound": 1}):
        for word in row.get("keywords", []):
            counts[word] += 1
            sentiments[word].append(float(row.get("compound", 0)))
    if not counts:
        return []
    # Illustrative training points; replace with historical labeled observations.
    model = Ridge(alpha=1.0).fit(
        np.array([[1, .1, 4], [5, .5, 6], [10, .8, 8]], dtype=float),
        np.array([1.2, 5.8, 11.5], dtype=float))
    output = []
    for word, count in counts.most_common(limit):
        avg = float(np.mean(sentiments[word]))
        velocity = float(model.predict([[count, avg, len(word)]])[0])
        item = {"keyword": word, "frequency": count,
                "avg_sentiment": round(avg, 3),
                "predicted_velocity": round(velocity, 2),
                "trend_status": "RISING" if velocity > 4 else "STABLE"}
        trend_metrics.update_one({"keyword": word},
            {"$set": {**item, "last_updated": datetime.now(timezone.utc)}},
            upsert=True)
        output.append(item)
    return output

def negative_summary(limit=20):
    pipeline = [{"$unwind": "$negative_words"},
                {"$group": {"_id": "$negative_words", "count": {"$sum": 1}}},
                {"$sort": {"count": -1}}, {"$limit": limit}]
    return [{"word": x["_id"], "count": x["count"]}
            for x in analytics.aggregate(pipeline)]
