# 🚀 Real-Time Analytics Platform (Python + Kafka + ClickHouse + React)

A **scalable real-time analytics backend** inspired by production-grade systems at Cloudflare and Netflix.  
This project demonstrates how to build a **streaming data pipeline** using modern backend technologies — fully open source and cloud-native.

---

## 🧱 Tech Stack

| Layer | Tools / Frameworks | Description |
|--------|--------------------|-------------|
| **Backend Services** | **Python (FastAPI)** | Core API for ingesting and serving analytics data |
| **Frontend** | **React + TypeScript** | Dashboard UI to visualize metrics |
| **Message Streaming** | **Kafka + Faust** | Real-time event streaming and windowed aggregations |
| **Databases** | **ClickHouse**, **Postgres**, **TimescaleDB** | OLAP, relational, and time-series storage |
| **Cache** | **Redis** | Caching and rate-limiting layer |
| **Monitoring** | **Prometheus + Grafana** | Metrics collection and visualization |
| **Logging** | **Elasticsearch + Kibana** | Centralized service logs |

---

## 🧩 System Overview

```
┌────────────┐       ┌───────────┐       ┌───────────────┐
│  Frontend  │──────▶│  FastAPI  │──────▶│   Kafka Topic  │
└────────────┘       └───────────┘       └───────────────┘
                                          │
                                          ▼
                                ┌──────────────────────┐
                                │     Faust Stream     │
                                │  (Windowed Aggs)     │
                                └──────────────────────┘
                                          │
                                          ▼
                                  ┌───────────────┐
                                  │  ClickHouse   │
                                  └───────────────┘
                                          │
                                          ▼
                          ┌────────────────────────────┐
                          │ Grafana / Kibana Dashboards │
                          └────────────────────────────┘
```

---

## 🧠 Project Milestones

### ✅ Milestone 1 — Core Event Pipeline
- Implement Kafka Producer (ingesting frontend events)
- Consumer writes raw events to Postgres and ClickHouse
- Redis cache added for fast lookups
- Prometheus metrics for API and Kafka throughput

### ✅ Milestone 2 — API & Monitoring Layer
- Build FastAPI service for event ingestion and queries
- Integrate Prometheus exporters for system metrics
- Configure Grafana dashboards
- Set up Elasticsearch + Kibana for logging

### 🚧 Milestone 3 — Scalable Stream Processing
- Introduce **Faust** for real-time stream aggregation
- Perform **1-minute tumbling window aggregations**
- Store results in ClickHouse
- Visualize real-time metrics in Grafana

---

## ⚙️ Setup Instructions

### 1️⃣ Clone Repository
```bash
git clone https://github.com/yourusername/realtime-analytics-platform.git
cd realtime-analytics-platform
```

### 2️⃣ Start Kafka, Databases, and Monitoring Stack
All services are defined in `docker-compose.yml`.

```bash
docker-compose up -d
```

### 3️⃣ Install Python Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4️⃣ Run Services Locally
```bash
uvicorn api.main:app --reload
python producer.py
python consumer.py
python faust_app.py worker -l info
```

### 5️⃣ Access Dashboards
| Service | URL |
|----------|-----|
| **FastAPI Docs** | http://localhost:8000/docs |
| **Grafana** | http://localhost:3000 |
| **Prometheus** | http://localhost:9090 |
| **Kibana** | http://localhost:5601 |
| **ClickHouse UI** | http://localhost:8123 |

---

## 🧮 Example Flow

1. Frontend sends user interaction to `/api/events`  
2. FastAPI forwards event to Kafka topic `events.raw`  
3. Faust aggregates by 1-minute windows → writes to ClickHouse  
4. Grafana visualizes in real-time  

---

## 📊 ClickHouse Tables

**events_raw**
| Column | Type | Description |
|---------|------|-------------|
| `user_id` | String | User identifier |
| `event_type` | String | Event name |
| `timestamp` | DateTime | Event time |
| `metadata` | JSON | Extra fields |

**events_agg**
| Column | Type | Description |
|---------|------|-------------|
| `event_type` | String | Aggregated event name |
| `bucket` | DateTime | Window end time |
| `count` | UInt64 | Number of events in window |

---

## 💡 Example Grafana Query

```sql
SELECT
  event_type,
  bucket AS time,
  count
FROM events_agg
ORDER BY time DESC
LIMIT 100;
```

---

## 🧩 Directory Structure

```
backend/
├── api/
│   ├── main.py
│   ├── routes/
│   │   └── events.py
│   └── models/
│       └── event.py
├── producer.py
├── consumer.py
├── faust_app.py
├── requirements.txt
├── docker-compose.yml
└── README.md
frontend/
├── src/
│   ├── App.tsx
│   ├── components/
│   └── services/api.ts
```

---

## 🧭 Roadmap

- [ ] Add session-based windowing  
- [ ] Redis caching for hot metrics  
- [ ] Alerts via Grafana / Slack  
- [ ] JWT Authentication  
- [ ] Auto-scaling Faust workers  

---

## 👨‍💻 Author

**Your Name**  
Backend Developer | Real-time Systems Enthusiast

---

## 📜 License

MIT License © 2025 Your Name
