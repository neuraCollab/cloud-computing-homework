"""Producer: periodically publishes calculation tasks, routed by operation name."""
import json
import os
import random
import time

import pika

from common import EXCHANGE, OPERATIONS, connect, declare_topology

INTERVAL = float(os.environ.get("INTERVAL_SECONDS", "2"))


def make_task(task_id: int) -> dict:
    op = random.choice(OPERATIONS)
    a = random.randint(-20, 100)
    # b == 0 is possible on purpose: "div" by zero must fail and end up in the DLQ
    b = random.randint(0, 10)
    return {"id": task_id, "op": op, "a": a, "b": b}


def main() -> None:
    connection = connect()
    channel = connection.channel()
    declare_topology(channel)
    task_id = 0
    print(f"producer started, sending a task every {INTERVAL}s", flush=True)
    while True:
        task_id += 1
        task = make_task(task_id)
        channel.basic_publish(
            exchange=EXCHANGE,
            routing_key=task["op"],
            body=json.dumps(task).encode(),
            properties=pika.BasicProperties(content_type="application/json", delivery_mode=2),
        )
        print(f"sent  routing_key={task['op']:<4} {task}", flush=True)
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
