import json
import psycopg2
import redis
from confluent_kafka import Consumer

c = Consumer({
    "bootstrap.servers": "localhost:9092",
    "group.id": "analytics-consumer",
    "auto.offset.reset": "earliest"
})
c.subscribe(["events.raw"])

r = redis.Redis(host="localhost", port=6379, db=0)

conn = psycopg2.connect("dbname=analytics user=user password=pass host=localhost")
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS events (
    user_id TEXT,
    event_type TEXT,
    timestamp TIMESTAMPTZ,
    metadata JSONB
);
""")
cur.execute("SELECT create_hypertable('events', 'timestamp', if_not_exists => TRUE);")
conn.commit()

while True:
    msg = c.poll(1.0)
    if msg is None: 
        continue
    event = json.loads(msg.value().decode("utf-8"))

    r.incr(f"count:{event['event_type']}")

    cur.execute(
        "INSERT INTO events (user_id, event_type, timestamp, metadata) VALUES (%s, %s, %s, %s)",
        (event["user_id"], event["event_type"], event["timestamp"], json.dumps(event["metadata"]))
    )
    conn.commit()
    print("Consumed:", event)
