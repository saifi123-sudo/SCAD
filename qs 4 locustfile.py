from locust import HttpUser, task, between
import os, random

class StatusUser(HttpUser):
    wait_time = between(1, 2)

    @task
    def check_status(self):
        order_id = f"order-{random.randint(1, 50)}"
        endpoint = os.getenv("ENDPOINT", "/status")
        if endpoint == "/stream":
            # Open the SSE stream, read one event, then close the connection.
            with self.client.get(endpoint, params={"order_id": order_id},
                                 stream=True, timeout=5, catch_response=True) as response:
                try:
                    for line in response.iter_lines():
                        if line and line.startswith(b"data:"):
                            response.success()
                            break
                    else:
                        response.failure("No SSE data event received")
                except Exception as exc:
                    response.failure(str(exc))
        else:
            self.client.get(endpoint, params={"order_id": order_id})
