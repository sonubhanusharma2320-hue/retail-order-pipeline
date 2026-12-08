import threading
import pika

from app.core.rabbitmq import get_rabbitmq_connection
from app.core.events import OrderEvent


EXCHANGE_NAME = "retail.events"
_publisher_state = threading.local()


def get_publisher_channel():
    connection = getattr(_publisher_state, "connection", None)
    channel = getattr(_publisher_state, "channel", None)

    if connection is not None and connection.is_open and channel is not None and channel.is_open:
        return channel

    connection = get_rabbitmq_connection()
    channel = connection.channel()

    channel.exchange_declare(
        exchange=EXCHANGE_NAME,
        exchange_type="topic",
        durable=True
    )

    _publisher_state.connection = connection
    _publisher_state.channel = channel

    return channel


def publish_event(event: OrderEvent):
    channel = get_publisher_channel()

    try:
        channel.basic_publish(
            exchange=EXCHANGE_NAME,
            routing_key=event.event_type.value,
            body=event.model_dump_json(),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
                message_id=str(event.event_id)
            )
        )
    except Exception:
        connection = getattr(_publisher_state, "connection", None)
        _publisher_state.connection = None
        _publisher_state.channel = None

        if connection is not None and connection.is_open:
            try:
                connection.close()
            except Exception:
                pass

        raise
