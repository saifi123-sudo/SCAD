from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from queue import Queue
from threading import Thread
from time import sleep
from uuid import uuid4

app = FastAPI(title="LibSeat Booking Spike")
work = Queue()
seats = set()
lock = __import__("threading").Lock()

class Booking(BaseModel):
    student_id: str
    seat_id: str

def slow_confirmation():
    while True:
        item = work.get()
        if item is None:
            break
        sleep(0.300)  # Simulated slow confirmation step
        work.task_done()

Thread(target=slow_confirmation, daemon=True).start()

@app.post("/v1/bookings")
def booking_sync(body: Booking):
    with lock:
        if body.seat_id in seats:
            raise HTTPException(409, "Seat already booked")
        seats.add(body.seat_id)
    sleep(0.300)
    return {"status": "confirmed", "student_id": body.student_id,
            "seat_id": body.seat_id}

@app.post("/v2/bookings")
def booking_queued(body: Booking):
    with lock:
        if body.seat_id in seats:
            raise HTTPException(409, "Seat already booked")
        seats.add(body.seat_id)
    job_id = str(uuid4())
    work.put({"job_id": job_id, "student_id": body.student_id,
              "seat_id": body.seat_id})
    return {"status": "received", "job_id": job_id}
