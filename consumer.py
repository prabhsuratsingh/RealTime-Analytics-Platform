import json
import psycopg2
import redis
from confluent_kafka import Consumer
from clickhouse_driver import Client
from datetime import datetime

c = Consumer({
    "bootstrap.servers": "localhost:9092",
    "group.id": "analytics-consumer",
    "auto.offset.reset": "earliest"
})
c.subscribe(["events.raw"])

r = redis.Redis(host="localhost", port=6379, db=0)

pg_conn = psycopg2.connect("dbname=analytics user=user password=pass host=localhost")
pg_cur = pg_conn.cursor()
pg_cur.execute("""
CREATE TABLE IF NOT EXISTS events (
    user_id TEXT,
    event_type TEXT,
    timestamp TIMESTAMPTZ,
    metadata JSONB
);
""")
pg_cur.execute("SELECT create_hypertable('events', 'timestamp', if_not_exists => TRUE);")
pg_conn.commit()

click = Client(host='localhost')
click.execute("""
CREATE TABLE IF NOT EXISTS events_agg (
    event_type String,
    bucket DateTime,
    count UInt32
) ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(bucket)
ORDER BY (bucket, event_type);
""")

print("✅ Consumer running...")
while True:
    msg = c.poll(1.0)
    if msg is None:
        continue
    event = json.loads(msg.value().decode("utf-8"))

    r.incr(f"count:{event['event_type']}")

    pg_cur.execute(
        "INSERT INTO events (user_id, event_type, timestamp, metadata) VALUES (%s, %s, %s, %s)",
        (event["user_id"], event["event_type"], event["timestamp"], json.dumps(event["metadata"]))
    )
    pg_conn.commit()

    bucket = datetime.utcnow().replace(second=0, microsecond=0)
    click.execute("INSERT INTO events_agg (event_type, bucket, count) VALUES", 
                  [(event["event_type"], bucket, 1)])
    print("Consumed:", event)
