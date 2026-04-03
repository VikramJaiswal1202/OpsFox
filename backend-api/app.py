import os
import time
import math
from fastapi import FastAPI
import redis
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI()

redis_client = redis.Redis(host=os.getenv("REDIS_HOST", "localhost"), port=6379, db=0, decode_responses=True)

# Instrument the FastAPI app
Instrumentator().instrument(app).expose(app)

@app.get("/")
def read_root():
    # Simulate heavy processing (CPU & some delay)
    start_time = time.time()
    
    # 1. CPU intensive task to act like "heavy processing"
    x = 0
    for i in range(1_000_000):
        x += math.sqrt(i)
        
    # 2. Redis operation (simulated caching/work)
    try:
        visits = redis_client.incr("visits")
    except redis.exceptions.ConnectionError:
        visits = -1
        
    duration = time.time() - start_time
    return {"status": "ok", "visits": visits, "processing_time_sec": round(duration, 4), "cpu_work_result": x}
