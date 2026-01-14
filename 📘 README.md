📘 README.md
# Lyftr AI – Backend Assignment  
**Containerized Webhook API (FastAPI + SQLite)**

This repository contains a production-style backend service built as part of the Lyftr AI Backend Assignment.

The service ingests WhatsApp-like webhook messages exactly once, validates HMAC signatures, stores data in SQLite, and exposes APIs for querying, analytics, health checks, and metrics.

---

## 🚀 Tech Stack
- **Language:** Python 3.11
- **Framework:** FastAPI
- **Database:** SQLite
- **Containerization:** Docker & Docker Compose
- **Validation:** Pydantic
- **Observability:** JSON logs, Prometheus-style metrics

---

## 🧱 Architecture Overview



Client (Webhook)
|
v
FastAPI Application
|
v
SQLite (Docker Volume)


- Idempotency is enforced via a database-level uniqueness constraint.
- All configuration is provided via environment variables (12-factor style).

---

## ⚙️ Configuration (Environment Variables)

| Variable | Description |
|--------|-------------|
| `DATABASE_URL` | SQLite DB path (e.g. `sqlite:////data/app.db`) |
| `WEBHOOK_SECRET` | Secret used to validate HMAC signatures |
| `LOG_LEVEL` | Logging level (default: INFO) |

---

## ▶️ How to Run

### Prerequisites
- Docker Desktop installed and running

### Start the service
```bash
docker compose up -d --build


The API will be available at:

http://localhost:8000

❤️ Health Checks
GET /health/live
GET /health/ready


/health/live returns 200 when the app is running.

/health/ready returns 200 only if:

Database is reachable

WEBHOOK_SECRET is configured

📩 Webhook Ingestion
Endpoint
POST /webhook

Request Body
{
  "message_id": "m1",
  "from": "+919876543210",
  "to": "+14155550100",
  "ts": "2025-01-15T10:00:00Z",
  "text": "Hello"
}

Signature Validation

Header: X-Signature

Computed as:

hex(HMAC_SHA256(secret=WEBHOOK_SECRET, raw_request_body))

Behavior

Invalid or missing signature → 401 Unauthorized

Valid first request → Message inserted, 200 OK

Duplicate message_id → No new insert, still 200 OK (idempotent)

📚 Messages API
List Messages
GET /messages

Query Parameters
Param	Description
limit	Pagination limit (1–100, default 50)
offset	Pagination offset
from	Filter by sender (exact match)
since	ISO-8601 UTC timestamp
q	Case-insensitive text search
Ordering

Messages are ordered by:

ts ASC, message_id ASC

Response Shape
{
  "data": [...],
  "total": 10,
  "limit": 2,
  "offset": 0
}

📊 Stats API
GET /stats


Returns:

Total number of messages

Unique sender count

Top senders (up to 10)

First and last message timestamps

📈 Metrics 
GET /metrics


Exposes Prometheus-style counters

Includes:

http_requests_total

webhook_requests_total

🪵 Logging

One JSON log entry per request

Includes:

timestamp

request method & path

status code

latency

Webhook logs also include:

message_id

result (created, duplicate, invalid_signature)

🧪 Idempotency & Persistence

SQLite table enforces PRIMARY KEY (message_id)

Duplicate webhook requests are handled gracefully

No duplicate rows are created

📦 Storage

SQLite database is stored under a Docker volume:

/data/app.db

🧠 Design Decisions

HMAC Validation: Performed on raw request bytes to avoid encoding issues.

Idempotency: Enforced at database level for correctness and simplicity.

Pagination: Uses limit / offset with a separate total count query.

Stats: Computed using SQL aggregation for reasonable performance.

🛠 Setup Used

VS Code + ChatGPT

🧾 Author

Anubhav