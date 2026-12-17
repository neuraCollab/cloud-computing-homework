"""Shared RabbitMQ topology and connection helper."""
import os
import time

import pika

RABBIT_HOST = os.environ.get("RABBIT_HOST", "rabbitmq")
RABBIT_USER = os.environ.get("RABBIT_USER", "guest")
RABBIT_PASS = os.environ.get("RABBIT_PASS", "guest")

# Direct exchange: the routing key is the operation name.
EXCHANGE = "calc.tasks"
QUEUE = "calc.tasks.queue"
OPERATIONS = ["add", "sub", "mul", "div", "sqrt"]

# Rejected messages are dead-lettered to this exchange/queue (DLQ).
DLX = "calc.dlx"
DLQ = "calc.dlq"
DLQ_ROUTING_KEY = "failed"


def connect(retries: int = 60, delay: float = 2.0) -> pika.BlockingConnection:
    params = pika.ConnectionParameters(
        host=RABBIT_HOST,
        credentials=pika.PlainCredentials(RABBIT_USER, RABBIT_PASS),
        heartbeat=30,
    )
    for attempt in range(1, retries + 1):
        try:
            return pika.BlockingConnection(params)
        except pika.exceptions.AMQPConnectionError:
            print(f"RabbitMQ not ready (attempt {attempt}/{retries}), retrying...", flush=True)
            time.sleep(delay)
    raise RuntimeError("could not connect to RabbitMQ")


def declare_topology(channel) -> None:
    """Idempotent: both producer and consumer call it, whoever starts first wins."""
    channel.exchange_declare(DLX, exchange_type="direct", durable=True)
    channel.queue_declare(DLQ, durable=True)
    channel.queue_bind(DLQ, DLX, routing_key=DLQ_ROUTING_KEY)

    channel.exchange_declare(EXCHANGE, exchange_type="direct", durable=True)
    channel.queue_declare(
        QUEUE,
        durable=True,
        arguments={
            "x-dead-letter-exchange": DLX,
            "x-dead-letter-routing-key": DLQ_ROUTING_KEY,
        },
    )
    for op in OPERATIONS:
        channel.queue_bind(QUEUE, EXCHANGE, routing_key=op)
