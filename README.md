# Distributed Social Media Analytics and Trend Prediction System

## Overview

The Distributed Social Media Analytics and Trend Prediction System collects social media text, processes posts through a distributed analytics pipeline, evaluates sentiment, identifies frequently discussed terms, and provides trend information through a dashboard API.

## Technology Stack

- **Python and FastAPI** – REST services for post ingestion and dashboard access.
- **MongoDB** – document storage for posts, sentiment analytics, and trend metrics.
- **Redis Streams** – message transport and distribution of processing tasks.
- **VADER Sentiment** – sentiment scoring for social media text.
- **Scikit-learn Ridge Regression** – trend prediction model.

## System Components

### 1. Ingestion Service

The ingestion service receives individual posts or batches of JSON post records. Each accepted record is placed on a Redis Stream so that analytics workers can process records independently.

### 2. Analytics Worker

Analytics workers consume queued records, calculate sentiment scores, identify relevant terms, and store the resulting analytics in MongoDB. Multiple worker processes can run concurrently.

### 3. MongoDB Data Storage

The application uses the following collections:

- `posts` – submitted social media records and their metadata.
- `analytics` – sentiment scores, sentiment labels, and extracted terms.
- `trend_metrics` – aggregated keyword and trend information.

### 4. Sentiment Analysis

The sentiment component uses VADER together with a domain vocabulary containing positive and negative expressions. Negative vocabulary examples include sad, sadness, depressed, depression, hate, angry, lonely, hopeless, anxiety, stress, pain, grief, disappointed, hurt, worried, and panic. The vocabulary is maintained in `sentiment.py`.

### 5. Trend Prediction Service

The trend service aggregates keyword activity and sentiment information and applies a Ridge Regression model to estimate trend direction. Meaningful forecasting depends on training with representative historical data.

### 6. Dashboard Gateway

The dashboard gateway provides summary statistics, trend information, negative vocabulary counts, and a browser-based dashboard view.

## Requirements

- Python 3.10 or later
- Docker and Docker Compose
- Python packages listed in `requirements.txt`

## Installation and Execution

1. Open a terminal in the project directory.
2. Start MongoDB and Redis:

   ```bash
   docker compose up -d
   ```

3. Install the Python dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the ingestion service:

   ```bash
   uvicorn ingestion_service:app --reload --port 8000
   ```

5. In a second terminal, start an analytics worker:

   ```bash
   python analytics_worker.py
   ```

6. Additional worker processes can be started in separate terminals to process queued records concurrently.
7. In another terminal, start the dashboard gateway:

   ```bash
   uvicorn dashboard_gateway:app --reload --port 8001
   ```

## API Endpoints

| Purpose | Endpoint |
|---|---|
| Interactive ingestion API documentation | `http://localhost:8000/docs` |
| Dashboard | `http://localhost:8001/` |
| Summary statistics | `http://localhost:8001/api/v1/summary` |
| Trend information | `http://localhost:8001/api/v1/trends` |
| Negative vocabulary counts | `http://localhost:8001/api/v1/negative-words` |

## Submitting JSON Records

The sample dataset is provided in `sample_posts.json`. Submit the file's JSON records to the bulk ingestion endpoint:

```bash
curl -X POST http://localhost:8000/api/v1/ingest/bulk \
  -H "Content-Type: application/json" \
  --data-binary @sample_posts.json
```

The bulk endpoint accepts up to 1,000 post objects in one request. Records are queued for asynchronous analytics, so a successful queue response indicates acceptance for processing rather than completion of sentiment analysis.

## Project Files

| File | Description |
|---|---|
| `schemas.py` | Request and data validation models |
| `database.py` | MongoDB connection and collection setup |
| `sentiment.py` | Sentiment scoring and vocabulary |
| `ingestion_service.py` | REST endpoints for post ingestion |
| `analytics_worker.py` | Redis Stream consumer and analytics processing |
| `trend_prediction_service.py` | Keyword aggregation and trend prediction |
| `dashboard_gateway.py` | Dashboard and reporting endpoints |
| `sample_posts.json` | Example social media records |
| `docker-compose.yml` | MongoDB and Redis services |
| `.env.example` | Example environment configuration |
| `requirements.txt` | Python dependencies |

## Operational Notes

Post ingestion and analytics processing are asynchronous. The sentiment output is a text classification signal and should not be interpreted as a medical or psychological diagnosis. The trend model's example training values are illustrative; reliable predictions require an appropriately sized historical dataset with representative labels.
