from locust import HttpUser, task, between
from uuid import uuid4
import random


class OrderPipelineUser(HttpUser):
    wait_time = between(1, 2)

    @task
    def create_order(self):
        payload = {
            "customer_id": f"CUST-{uuid4().hex[:8]}",
            "items": [
                {"product": "Keyboard", "quantity": random.randint(1, 3)}
            ],
            "total_amount": random.randint(500, 5000),
            "language": random.choice(["en", "hi", "gu"])
        }

        self.client.post(
            "/orders/",
            json=payload,
            name="Create Order"
        )
