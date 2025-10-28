# Real-Time Analytics Platform

A production-style **real-time analytics system** built with Python, Kafka, Redis, TimescaleDB, ClickHouse, FastAPI, Prometheus, Grafana, and a React + TypeScript frontend.

---

## 🚀 Features

- **Real-Time Event Ingestion** with Kafka
- **Hot Metrics Caching** via Redis
- **Time-Series Storage** in TimescaleDB
- **Analytical Queries** with ClickHouse
- **FastAPI Backend** exposing metrics & analytics endpoints
- **React + TypeScript Dashboard** for visualization
- **Monitoring** using Prometheus + Grafana

---

## 🧩 Architecture Overview

```
Producers  →  Kafka  →  Consumer
                         ├── Redis (realtime counters)
                         ├── TimescaleDB (time-series)
                         └── ClickHouse (analytics)
                                 ↓
                           FastAPI Backend
                                 ↓
                          React + TypeScript Frontend
                                 ↓
                   Prometheus + Grafana (monitoring)
```

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/prabhsuratsingh/RealTime-Analytics-Platform.git
cd /RealTime-Analytics-Platform
```

### 2️⃣ Start the Infrastructure
```bash
docker-compose up -d
```

This starts:
- Kafka + Zookeeper
- Redis
- TimescaleDB
- ClickHouse
- Prometheus + Grafana

### 3️⃣ Install Backend Dependencies
```bash
pip install -r requirements.txt
```

### 4️⃣ Run the Services
```bash
python producer.py    # Simulates events
python consumer.py    # Consumes and stores events
uvicorn app:app --reload --port 8000
```

### 5️⃣ Start the Frontend
```bash
cd client
npm install
npm run dev
```

---

## 📊 API Endpoints

| Endpoint | Description |
|-----------|--------------|
| `/realtime` | Fetch live counters from Redis |
| `/timeseries` | Retrieve events grouped by minute from TimescaleDB |
| `/analytics/top-events` | Get top event types (last hour) from ClickHouse |
| `/metrics` | Prometheus metrics endpoint |

---

## 📈 Monitoring

### Prometheus
Runs at [http://localhost:9090](http://localhost:9090)

### Grafana
Runs at [http://localhost:3000](http://localhost:3000)

Add Prometheus (`http://prometheus:9090`) as a data source and import dashboards for API latency, event counts, etc.

---

## 🧱 Technologies Used

| Layer | Tech |
|--------|------|
| **Backend** | Python (FastAPI), Redis, Kafka, TimescaleDB, ClickHouse |
| **Frontend** | React + TypeScript |
| **Monitoring** | Prometheus + Grafana |
| **Messaging** | Kafka |

---

## 👤 Author
**Prabhsurat Singh**  
*Backend Developer | Data Infrastructure Enthusiast*

---
