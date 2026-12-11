from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from database import posts, analytics
from trend_prediction_service import compute_trends, negative_summary

app = FastAPI(title="Social Analytics Dashboard - MongoDB")

@app.get("/api/v1/summary")
def summary():
    return {"total_posts": posts.count_documents({}),
            "positive": analytics.count_documents({"sentiment": "POSITIVE"}),
            "negative": analytics.count_documents({"sentiment": "NEGATIVE"}),
            "neutral": analytics.count_documents({"sentiment": "NEUTRAL"})}

@app.get("/api/v1/trends")
def trends():
    return {"trends": compute_trends()}

@app.get("/api/v1/negative-words")
def negative_words():
    return {"negative_words": negative_summary()}

@app.get("/", response_class=HTMLResponse)
def dashboard():
    s, t, n = summary(), compute_trends(), negative_summary()
    trend_rows = "".join(
        f"<tr><td>{x['keyword']}</td><td>{x['frequency']}</td>"
        f"<td>{x['avg_sentiment']}</td><td>{x['predicted_velocity']}</td>"
        f"<td>{x['trend_status']}</td></tr>" for x in t)
    neg_rows = "".join(
        f"<tr><td>{x['word']}</td><td>{x['count']}</td></tr>" for x in n)
    html = (
        "<!doctype html><html><head><title>Social Analytics</title>"
        "<style>body{font-family:Arial;margin:32px;background:#f4f6f8;color:#172033}"
        ".cards{display:flex;gap:14px;flex-wrap:wrap}.card{background:white;padding:18px;"
        "border-radius:9px;min-width:130px}table{border-collapse:collapse;background:white;"
        "width:100%;margin:14px 0 28px}td,th{padding:10px;border:1px solid #d5dbe5;"
        "text-align:left}th{background:#e8edf5}</style></head><body>"
        "<h1>Distributed Social Media Analytics</h1>"
        "<p>MongoDB storage | Redis Streams | Parallel sentiment workers</p>"
        "<div class='cards'>"
        f"<div class='card'>Total posts<h2>{s['total_posts']}</h2></div>"
        f"<div class='card'>Positive<h2>{s['positive']}</h2></div>"
        f"<div class='card'>Negative<h2>{s['negative']}</h2></div>"
        f"<div class='card'>Neutral<h2>{s['neutral']}</h2></div></div>"
        "<h2>Trending keywords</h2><table><tr><th>Keyword</th><th>Frequency</th>"
        "<th>Avg sentiment</th><th>Predicted velocity</th><th>Status</th></tr>"
        f"{trend_rows or '<tr><td colspan=5>No trend data yet</td></tr>'}</table>"
        "<h2>Frequently detected negative words</h2><table><tr><th>Word</th>"
        f"<th>Count</th></tr>{neg_rows or '<tr><td colspan=2>No negative words detected</td></tr>'}"
        "</table></body></html>")
    return html
