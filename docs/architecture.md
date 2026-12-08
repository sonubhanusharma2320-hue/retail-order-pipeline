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


## Design Trade-offs

### 1. Event-driven architecture vs synchronous processing
- Chosen: Event-driven processing with RabbitMQ.
- Benefit: Order, Payment and Fulfillment workers operate independently and can scale separately.
- Trade-off: Adds message-broker infrastructure and eventual consistency compared with a simpler synchronous design.

### 2. RabbitMQ topic exchange vs direct communication
- Chosen: Durable topic exchange with routing keys.
- Benefit: Events can be routed to multiple independent consumers without tightly coupling services.
- Trade-off: Queue bindings and routing configuration require additional maintenance.

### 3. Manual acknowledgements vs automatic acknowledgements
- Chosen: Manual acknowledgements with prefetch count 1.
- Benefit: Messages remain eligible for redelivery if a worker disconnects before acknowledgement.
- Trade-off: Processing throughput may be lower, and duplicate processing must be considered.

### 4. Retry queues and DLQ vs unlimited retries
- Chosen: Delayed retries with a maximum of 3 retries, followed by a Dead Letter Queue.
- Benefit: Temporary failures can recover while repeatedly failing messages are isolated.
- Trade-off: Failed messages need monitoring and may require manual investigation or replay.

### 5. JSON localization files vs hard-coded strings
- Chosen: Separate English, Hindi and Gujarati JSON translation files.
- Benefit: New languages and message changes can be managed without scattering strings across workers.
- Trade-off: Translation keys must remain consistent across language files.

### 6. Persistent RabbitMQ connections vs opening a connection per event
- Chosen: Reuse connections and channels per worker thread.
- Benefit: Reduces repeated connection setup overhead.
- Trade-off: Connection lifecycle and error recovery require additional handling.

## Limitations and Reliability Considerations

The current implementation demonstrates message redelivery, retries and dead-letter handling. Retry republishing and acknowledgement are not implemented as one atomic transaction, so duplicate delivery is possible. Production deployments should use idempotent consumers and publisher confirms for stronger delivery guarantees.
