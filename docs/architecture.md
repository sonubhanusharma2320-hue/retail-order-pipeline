# Retail Order Pipeline Architecture

## Overview

The Retail Order Pipeline is an event-driven order processing system built with Python, FastAPI and RabbitMQ.

## Architecture Flow

```mermaid
flowchart TD
    A[Client] --> B[FastAPI Order API]
    B --> C[Order Created Event]
    C --> D[RabbitMQ Topic Exchange]
    D --> E[Order Worker]
    D --> F[Payment Worker]
    F --> G[Order Paid Event]
    G --> D
    D --> H[Fulfillment Worker]
    H --> I[Order Fulfilled Event]
    I --> D
```

## Components

- **FastAPI:** Accepts order requests and publishes order events.
- **RabbitMQ:** Routes events using a durable topic exchange.
- **Order Worker:** Processes order creation events.
- **Payment Worker:** Processes payments and publishes order.paid events.
- **Fulfillment Worker:** Processes paid orders and publishes order.fulfilled events.
- **Retry Queues:** Retry failed messages with a 10-second delay, up to 3 retries.
- **Dead Letter Queue:** Stores messages after retry exhaustion.
- **Localization:** Supports English, Hindi and Gujarati messages using JSON translation files.

## Reliability

Messages are published as persistent messages. Workers use manual acknowledgements and prefetch count 1. Unacknowledged messages are requeued by RabbitMQ when a worker disconnects, allowing recovery after a crash.

## Event Sequence

1. Client submits an order.
2. API publishes order.created.
3. Order Worker processes the creation event.
4. Payment Worker processes the order and publishes order.paid.
5. Fulfillment Worker processes the paid order and publishes order.fulfilled.

## Localization

The API accepts language values en, hi and gu. The selected language is carried in the event payload and used by workers.
