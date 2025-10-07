from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
import redis
from datetime import datetime, timedelta

app = FastAPI()
origins = [
    "http://localhost:3000",  # React dev server
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
r = redis.Redis(host="localhost", port=6379, db=0)

conn = psycopg2.connect("dbname=analytics user=user password=pass host=localhost")
cur = conn.cursor()

@app.get("/realtime")
def realtime_metrics():
    counters = {key.decode(): int(r.get(key)) for key in r.keys("count:*")}
    return {"counters": counters}

@app.get("/timeseries")
def timeseries():
    cur.execute("SELECT time_bucket('1 minute', timestamp), count(*) FROM events GROUP BY 1 ORDER BY 1 DESC LIMIT 10;")
    rows = cur.fetchall()
    return [{"bucket": str(r[0]), "count": r[1]} for r in rows]
