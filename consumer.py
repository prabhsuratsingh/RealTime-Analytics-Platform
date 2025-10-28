# import json
# import psycopg2
# import redis
# from confluent_kafka import Consumer
# from clickhouse_driver import Client
# from datetime import datetime

# c = Consumer({
#     "bootstrap.servers": "localhost:9092",
#     "group.id": "analytics-consumer",
#     "auto.offset.reset": "earliest"
# })
# c.subscribe(["events.raw"])

# r = redis.Redis(host="localhost", port=6379, db=0)

# pg_conn = psycopg2.connect("dbname=analytics user=user password=pass host=localhost")
# pg_cur = pg_conn.cursor()
# pg_cur.execute("""
# CREATE TABLE IF NOT EXISTS events (
#     user_id TEXT,
#     event_type TEXT,
#     timestamp TIMESTAMPTZ,
#     metadata JSONB
# );
# """)
# pg_cur.execute("SELECT create_hypertable('events', 'timestamp', if_not_exists => TRUE);")
# pg_conn.commit()

# click = Client(host='localhost')
# click.execute("""
# CREATE TABLE IF NOT EXISTS events_agg (
#     event_type String,
#     bucket DateTime,
#     count UInt32
# ) ENGINE = SummingMergeTree()
# PARTITION BY toYYYYMM(bucket)
# ORDER BY (bucket, event_type);
# """)

# print("✅ Consumer running...")
# while True:
#     msg = c.poll(1.0)
#     if msg is None:
#         continue
#     event = json.loads(msg.value().decode("utf-8"))

#     r.incr(f"count:{event['event_type']}")

#     pg_cur.execute(
#         "INSERT INTO events (user_id, event_type, timestamp, metadata) VALUES (%s, %s, %s, %s)",
#         (event["user_id"], event["event_type"], event["timestamp"], json.dumps(event["metadata"]))
#     )
#     pg_conn.commit()

#     bucket = datetime.utcnow().replace(second=0, microsecond=0)
#     click.execute("INSERT INTO events_agg (event_type, bucket, count) VALUES", 
#                   [(event["event_type"], bucket, 1)])
#     print("Consumed:", event)


import json
import psycopg2
import redis
from confluent_kafka import Consumer
from clickhouse_driver import Client
from datetime import datetime
import threading
import time

# ----------------------------
# Kafka Consumer Configs
# ----------------------------
RAW_TOPIC = "events.raw"
AGG_TOPIC = "events.aggregated"
BOOTSTRAP_SERVERS = "localhost:9092"

# ----------------------------
# Initialize connections
# ----------------------------
redis_client = redis.Redis(host="localhost", port=6379, db=0)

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

# ----------------------------
# Raw Events Consumer
# ----------------------------
def consume_raw_events():
    consumer = Consumer({
        "bootstrap.servers": BOOTSTRAP_SERVERS,
        "group.id": "analytics-raw-consumer",
        "auto.offset.reset": "earliest"
    })
    consumer.subscribe([RAW_TOPIC])

    print("✅ Listening for RAW events...")

    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            continue

        try:
            event = json.loads(msg.value().decode("utf-8"))

            # Redis — quick counts cache
            redis_client.incr(f"count:{event['event_type']}")

            # Postgres — raw event storage
            pg_cur.execute(
                "INSERT INTO events (user_id, event_type, timestamp, metadata) VALUES (%s, %s, %s, %s)",
                (event["user_id"], event["event_type"], event["timestamp"], json.dumps(event["metadata"]))
            )
            pg_conn.commit()

            # ClickHouse — raw-level aggregation (optional)
            bucket = datetime.utcnow().replace(second=0, microsecond=0)
            click.execute(
                "INSERT INTO events_agg (event_type, bucket, count) VALUES",
                [(event["event_type"], bucket, 1)]
            )

            print(f"[RAW] ✅ {event['event_type']} recorded")

        except Exception as e:
            print("❌ Error processing raw event:", e)


# ----------------------------
# Aggregated Events Consumer
# ----------------------------
def consume_aggregated_events():
    consumer = Consumer({
        "bootstrap.servers": BOOTSTRAP_SERVERS,
        "group.id": "analytics-agg-consumer",
        "auto.offset.reset": "earliest"
    })
    consumer.subscribe([AGG_TOPIC])

    print("✅ Listening for AGGREGATED events...")

    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            continue

        try:
            batch = json.loads(msg.value().decode("utf-8"))
            if not isinstance(batch, list):
                batch = [batch]

            data = [
                (b["event_type"], datetime.fromisoformat(b["window_end"]), int(b["count"]))
                for b in batch
            ]

            click.execute(
                "INSERT INTO events_agg (event_type, bucket, count) VALUES",
                data
            )

            print(f"[AGG] ✅ {len(data)} window aggregates written to ClickHouse")

        except Exception as e:
            print("❌ Error processing aggregate batch:", e)


# ----------------------------
# Run both consumers in parallel
# ----------------------------
if __name__ == "__main__":
    t1 = threading.Thread(target=consume_raw_events)
    t2 = threading.Thread(target=consume_aggregated_events)

    t1.start()
    t2.start()

    while True:
        time.sleep(10)
