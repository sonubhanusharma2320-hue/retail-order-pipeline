
import pika

from app.core.publisher import EXCHANGE_NAME


MAX_RETRIES = 3
RETRY_EXCHANGE = "retail.retry"
DLX_EXCHANGE = "retail.dlx"

QUEUES = [
    ("order.created", "order.created.v2"),
    ("order.created", "payment.processing.v2"),
    ("order.paid", "order.fulfillment.v2"),
]


def setup_retry_queues(channel):
    channel.exchange_declare(
        exchange=EXCHANGE_NAME,
        exchange_type="topic",
        durable=True
    )

    channel.exchange_declare(
        exchange=RETRY_EXCHANGE,
        exchange_type="direct",
        durable=True
    )

    channel.exchange_declare(
        exchange=DLX_EXCHANGE,
        exchange_type="direct",
        durable=True
    )

    for routing_key, queue_name in QUEUES:
        retry_queue = f"{queue_name}.retry.direct"
        dead_queue = f"{queue_name}.dlq"

        channel.queue_declare(
            queue=queue_name,
            durable=True,
            arguments={
                "x-dead-letter-exchange": DLX_EXCHANGE,
                "x-dead-letter-routing-key": dead_queue
            }
        )

        channel.queue_bind(
            exchange=EXCHANGE_NAME,
            queue=queue_name,
            routing_key=routing_key
        )

        channel.queue_declare(
            queue=retry_queue,
            durable=True,
            arguments={
                "x-message-ttl": 10000,
                "x-dead-letter-exchange": "",
                "x-dead-letter-routing-key": queue_name
            }
        )

        channel.queue_bind(
            exchange=RETRY_EXCHANGE,
            queue=retry_queue,
            routing_key=retry_queue
        )

        channel.queue_declare(
            queue=dead_queue,
            durable=True
        )

        channel.queue_bind(
            exchange=DLX_EXCHANGE,
            queue=dead_queue,
            routing_key=dead_queue
        )


def handle_failed_message(
    channel,
    method,
    properties,
    body,
    queue_name,
    error
):
    headers = dict(properties.headers or {})
    retry_count = headers.get("x-retry-count", 0)

    if retry_count < MAX_RETRIES:
        headers["x-retry-count"] = retry_count + 1

        channel.basic_publish(
            exchange=RETRY_EXCHANGE,
            routing_key=f"{queue_name}.retry.direct",
            body=body,
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
                headers=headers
            )
        )

        print(f"Retry scheduled: {retry_count + 1}/{MAX_RETRIES}")

    else:
        headers["failure_reason"] = str(error)

        channel.basic_publish(
            exchange=DLX_EXCHANGE,
            routing_key=f"{queue_name}.dlq",
            body=body,
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
                headers=headers
            )
        )

        print("Maximum retries reached. Message sent to DLQ.")

    channel.basic_ack(
        delivery_tag=method.delivery_tag
    )
