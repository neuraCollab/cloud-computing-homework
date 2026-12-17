"""Consumer: applies operations, appends results to a log;
on failure rejects the message (requeue=False) so it goes to the DLQ."""
import json
import math
import os
from datetime import datetime, timezone

from common import QUEUE, connect, declare_topology

LOG_FILE = os.environ.get("LOG_FILE", "/logs/results.log")

OPERATIONS = {
    "add": lambda a, b: a + b,
    "sub": lambda a, b: a - b,
    "mul": lambda a, b: a * b,
    "div": lambda a, b: a / b,        # ZeroDivisionError when b == 0
    "sqrt": lambda a, b: math.sqrt(a),  # ValueError when a < 0
}


def log(line: str) -> None:
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    entry = f"{stamp} {line}"
    print(entry, flush=True)
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(entry + "\n")


def on_message(channel, method, properties, body) -> None:
    try:
        task = json.loads(body)
        result = OPERATIONS[task["op"]](task["a"], task["b"])
    except Exception as err:  # any processing failure -> reject to DLQ
        log(f"FAILED body={body.decode(errors='replace')} "
            f"error={type(err).__name__}: {err} -> DLQ")
        channel.basic_nack(method.delivery_tag, requeue=False)
        return
    log(f"OK     id={task['id']} {task['op']}({task['a']}, {task['b']}) = {result}")
    channel.basic_ack(method.delivery_tag)


def main() -> None:
    connection = connect()
    channel = connection.channel()
    declare_topology(channel)
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(QUEUE, on_message)
    print("consumer started, waiting for tasks...", flush=True)
    channel.start_consuming()


if __name__ == "__main__":
    main()
