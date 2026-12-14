from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from time import sleep
import asyncio, json

app = FastAPI(title="CampusEats Order Status Spike")
statuses = {f"order-{i}": "received" for i in range(1, 51)}

async def simulator():
    stages = ["received", "cooking", "ready"]
    while True:
        await asyncio.sleep(1)
        for key, value in list(statuses.items()):
            statuses[key] = stages[(stages.index(value) + 1) % len(stages)]

@app.on_event("startup")
async def start_simulator():
    asyncio.create_task(simulator())

@app.get("/status")
def poll(order_id: str):
    return {"order_id": order_id, "status": statuses.get(order_id, "unknown")}

@app.get("/stream")
async def stream(order_id: str):
    async def events():
        previous = None
        while True:
            current = statuses.get(order_id, "unknown")
            if current != previous:
                yield f"data: {json.dumps({'order_id': order_id, 'status': current})}\\n\\n"
                previous = current
            await asyncio.sleep(0.25)
    return StreamingResponse(events(), media_type="text/event-stream")
