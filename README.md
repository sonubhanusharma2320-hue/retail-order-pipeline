# Retail Order Pipeline

An event-driven retail order processing system built using Python, FastAPI and RabbitMQ.

## Features
- Event-driven order lifecycle: order.created, order.paid and order.fulfilled.
- Independent Order, Payment and Fulfillment workers.
- RabbitMQ topic exchange and durable queues.
- Retry mechanism with delayed retry queues.
- Dead Letter Queue (DLQ) after maximum retries.
- Crash recovery through RabbitMQ message redelivery.
- English, Hindi and Gujarati localization.
- Automated tests using pytest.
- API performance testing using Locust.

## Technology Stack
- Python 3.11
- FastAPI
- RabbitMQ
- Docker Compose
- Pika
- Pydantic
- Pytest
- Locust

## Project Setup

### 1. Clone the repository
```bash
git clone https://github.com/sonubhanusharma2320-hue/retail-order-pipeline.git
cd retail-order-pipeline
```

### 2. Create and activate virtual environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```cmd
copy .env.example .env
```
Edit `.env` and set your local RabbitMQ credentials. Never commit `.env`.

### 5. Start RabbitMQ
```bash
docker compose up -d
```

### 6. Start the API
```bash
uvicorn app.main:app --reload
```

### 7. Start the workers in separate terminals
```bash
python -m app.workers.order_worker
python -m app.workers.payment_worker
python -m app.workers.fulfillment_worker
```

## API Documentation
After starting the API, open:
- http://127.0.0.1:8000/docs
- http://127.0.0.1:8000/health

## Localization
The API supports three languages:
- en: English
- hi: Hindi
- gu: Gujarati

Pass the language in the order request payload.

## Reliability
Failed messages are retried up to 3 times with a 10-second delay. Messages that exceed the retry limit are routed to a Dead Letter Queue. Unacknowledged messages are requeued by RabbitMQ when a worker disconnects.

## Testing
Run automated tests:
```bash
pytest -v
```

## Load Testing
Run the Locust API load test:
```bash
locust -f locustfile.py --headless -u 10 -r 2 -t 30s --host http://127.0.0.1:8000
```

See `docs/load-test-report.md` for baseline and optimized results.

## Documentation
- `docs/architecture.md`: System architecture
- `docs/event-schema.json`: Event schema
- `docs/load-test-report.md`: Performance comparison

## License
This project is developed for educational and internship assignment purposes.
