import json
import time

import pika

from app.core.rabbitmq import get_rabbitmq_connection
from app.core.events import EventType, OrderEvent
from app.core.publisher import publish_event
from app.core.queue_config import (
    setup_retry_queues,
    handle_failed_message
)
from app.locales.translator import get_message


QUEUE_NAME = "payment.processing.v2"


def process_payment(event_data):
    language = event_data.get("payload", {}).get("language", "en")

    print("\n========== PAYMENT PROCESSING ==========")
    print(f"Order ID: {event_data['order_id']}")
    print(get_message("payment_processing", language))

    time.sleep(2)

    paid_event = OrderEvent(
        order_id=event_data["order_id"],
        event_type=EventType.ORDER_PAID,
        payload={
            "customer_id": event_data["payload"]["customer_id"],
            "total_amount": event_data["payload"]["total_amount"],
            "payment_status": "paid",
            "language": language
        }
    )

    publish_event(paid_event)

    print(get_message("payment_successful", language))
    print(f"Payment Event: {paid_event.event_type.value}")
    print("========================================\n")


def start_worker():
    while True:
        try:
            connection = get_rabbitmq_connection()
            channel = connection.channel()

            setup_retry_queues(channel)
            channel.basic_qos(prefetch_count=1)

            def callback(ch, method, properties, body):
                try:
                    event_data = json.loads(body.decode("utf-8"))
                    process_payment(event_data)
                    ch.basic_ack(delivery_tag=method.delivery_tag)

                except Exception as exc:
                    print(f"Payment processing failed: {exc}")
                    handle_failed_message(
                        ch, method, properties, body, QUEUE_NAME, exc
                    )

            channel.basic_consume(
                queue=QUEUE_NAME,
                on_message_callback=callback
            )

            print("Payment Worker started with retry and DLQ.")
            channel.start_consuming()

        except (pika.exceptions.AMQPError, OSError) as exc:
            print(f"RabbitMQ connection error: {exc}")
            print("Retrying connection in 5 seconds...")
            time.sleep(5)


if __name__ == "__main__":
    start_worker()
