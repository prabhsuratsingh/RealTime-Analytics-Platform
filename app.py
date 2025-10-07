from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
import redis, psycopg2
from clickhouse_driver import Client
from prometheus_client import Counter, generate_latest

app = FastAPI(title="Real-Time Analytics API")

origins = [
    "http://localhost:3001",  
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

r = redis.Redis(host="localhost", port=6379, db=0)

pg_conn = psycopg2.connect("dbname=analytics user=user password=pass host=localhost")
pg_cur = pg_conn.cursor()

click = Client(host='localhost')

event_counter = Counter("processed_events_total", "Total number of processed events", ["event_type"])

@app.get("/realtime")
def realtime_metrics():
    counters = {key.decode(): int(r.get(key)) for key in r.keys("count:*")}
    for key in counters.keys():
        event_counter.labels(event_type=key.replace("count:", "")).inc()
    return {"counters": counters}

@app.get("/timeseries")
def timeseries():
    pg_cur.execute("SELECT time_bucket('1 minute', timestamp), count(*) FROM events GROUP BY 1 ORDER BY 1 DESC LIMIT 10;")
    rows = pg_cur.fetchall()
    return [{"bucket": str(r[0]), "count": r[1]} for r in rows]

@app.get("/analytics/top-events")
def top_events():
    rows = click.execute("""
        SELECT event_type, SUM(count) AS total
        FROM events_agg
        WHERE bucket > now() - INTERVAL 1 HOUR
        GROUP BY event_type
        ORDER BY total DESC
        LIMIT 10
    """)
    return [{"event_type": r[0], "count": r[1]} for r in rows]

@app.get("/metrics")
def metrics():
    return PlainTextResponse(generate_latest())
