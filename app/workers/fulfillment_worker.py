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


QUEUE_NAME = "order.fulfillment.v2"


def process_fulfillment(event_data):
    language = event_data.get("payload", {}).get("language", "en")

    print("\n========== ORDER FULFILLMENT ==========")
    print(f"Order ID: {event_data['order_id']}")
    print(get_message("order_fulfilling", language))

    time.sleep(2)

    fulfilled_event = OrderEvent(
        order_id=event_data["order_id"],
        event_type=EventType.ORDER_FULFILLED,
        payload={
            "customer_id": event_data["payload"]["customer_id"],
            "total_amount": event_data["payload"]["total_amount"],
            "payment_status": "paid",
            "fulfillment_status": "fulfilled",
            "language": language
        }
    )

    publish_event(fulfilled_event)

    print(get_message("order_fulfilled", language))
    print(f"Event: {fulfilled_event.event_type.value}")
    print("=======================================\n")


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
                    process_fulfillment(event_data)
                    ch.basic_ack(delivery_tag=method.delivery_tag)

                except Exception as exc:
                    print(f"Fulfillment failed: {exc}")
                    handle_failed_message(
                        ch, method, properties, body, QUEUE_NAME, exc
                    )

            channel.basic_consume(
                queue=QUEUE_NAME,
                on_message_callback=callback
            )

            print("Fulfillment Worker started with retry and DLQ.")
            channel.start_consuming()

        except (pika.exceptions.AMQPError, OSError) as exc:
            print(f"RabbitMQ connection error: {exc}")
            print("Retrying connection in 5 seconds...")
            time.sleep(5)


if __name__ == "__main__":
    start_worker()
