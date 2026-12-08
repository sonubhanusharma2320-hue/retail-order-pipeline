import json
import time

import pika

from app.core.rabbitmq import get_rabbitmq_connection
from app.core.queue_config import (
    setup_retry_queues,
    handle_failed_message
)
from app.locales.translator import get_message


QUEUE_NAME = "order.created.v2"


def process_order(message):
    event = json.loads(message)
    language = event.get("payload", {}).get("language", "en")

    print("\n========== ORDER CREATED ==========")
    print(f"Order ID: {event['order_id']}")
    print(f"Event Type: {event['event_type']}")
    print(f"Payload: {event['payload']}")
    print(get_message("order_created", language))
    print("===================================\n")


def start_worker():
    while True:
        try:
            connection = get_rabbitmq_connection()
            channel = connection.channel()

            setup_retry_queues(channel)
            channel.basic_qos(prefetch_count=1)

            def callback(ch, method, properties, body):
                try:
                    process_order(body.decode("utf-8"))
                    ch.basic_ack(delivery_tag=method.delivery_tag)

                except Exception as exc:
                    print(f"Order processing failed: {exc}")
                    handle_failed_message(
                        ch, method, properties, body, QUEUE_NAME, exc
                    )

            channel.basic_consume(
                queue=QUEUE_NAME,
                on_message_callback=callback
            )

            print("Order Worker started with retry and DLQ.")
            channel.start_consuming()

        except (pika.exceptions.AMQPError, OSError) as exc:
            print(f"RabbitMQ connection error: {exc}")
            print("Retrying connection in 5 seconds...")
            time.sleep(5)


if __name__ == "__main__":
    start_worker()
