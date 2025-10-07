import json, time, random
from confluent_kafka import Producer
from datetime import datetime

p = Producer({"bootstrap.servers": "localhost:9092"})

event_types = ["page_view", "click", "signup"]

while True:
    event = {
        "user_id": str(random.randint(1, 1000)),
        "event_type": random.choice(event_types),
        "timestamp": datetime.utcnow().isoformat(),
        "metadata": {"url": random.choice(["/home", "/about", "/pricing"])}
    }
    p.produce("events.raw", key=event["user_id"], value=json.dumps(event))
    p.flush()
    print("Produced:", event)
    time.sleep(1)
