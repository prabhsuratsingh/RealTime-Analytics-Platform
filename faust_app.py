import faust
from datetime import timedelta

app = faust.App(
    "analytics-stream",
    broker="kafka://localhost:9092",
    store="memory://",
)

class Event(faust.Record, serializer="json"):
    user_id: str
    event_type: str
    timestamp: str
    metadata: dict

raw_topic = app.topic("events.raw", value_type=Event)
agg_topic = app.topic("events.aggregated", partitions=1)

# Windowed table: 1-minute tumbling windows
event_counts = app.Table(
    "event_counts",
    default=int,
    partitions=1,
).tumbling(timedelta(minutes=1), expires=timedelta(minutes=5))

@app.agent(raw_topic)
async def process_events(stream):
    async for event in stream:
        event_counts[event.event_type] += 1

# Periodically publish windowed results
@app.timer(interval=10.0)
async def publish_aggregates():
    now = app.now()
    results = []
    for event_type, windowed in event_counts.items():
        for window, count in windowed.items():
            window_end = window[1].isoformat()
            results.append({"event_type": event_type, "window_end": window_end, "count": count})
    if results:
        await agg_topic.send(value=results)
        print(f"Published aggregates ({len(results)})")

if __name__ == "__main__":
    app.main()
