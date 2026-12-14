from locust import HttpUser, task, between
from uuid import uuid4

class BookingUser(HttpUser):
    wait_time = between(1, 3)

    @task
    def create_booking(self):
        payload = {
            "student_id": f"student-{uuid4().hex[:8]}",
            "seat_id": f"seat-{uuid4().hex[:8]}"
        }
        # Set ENDPOINT=/v1/bookings or /v2/bookings in separate runs.
        import os
        endpoint = os.getenv("ENDPOINT", "/v1/bookings")
        self.client.post(endpoint, json=payload)
