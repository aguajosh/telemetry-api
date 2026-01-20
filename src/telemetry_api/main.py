"""
Telemetry API - A FastAPI application with Prometheus metrics and structured logging
"""

import logging
import random
import time

from fastapi import FastAPI, HTTPException
from prometheus_fastapi_instrumentator import Instrumentator

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
)
logger = logging.getLogger("telemetry-api")

app = FastAPI(
    title="Telemetry API",
    description="An API that emits metrics and logs for observability",
    version="1.0.0",
)

Instrumentator().instrument(app).expose(app)

items_db = {
    1: {"id": 1, "name": "Widget", "status": "active"},
    2: {"id": 2, "name": "Gadget", "status": "active"},
    3: {"id": 3, "name": "Gizmo", "status": "inactive"},
}


@app.get("/")
def root():
    logger.info("Health check requested")
    return {"status": "healthy", "service": "telemetry-api"}


@app.get("/items")
def get_items():
    logger.info("Fetching all items, count: %s", len(items_db))
    return {"items": list(items_db.values())}


@app.get("/items/{item_id}")
def get_item(item_id: int):
    logger.debug("Looking up item with id: %s", item_id)

    if item_id not in items_db:
        logger.warning("Item not found: %s", item_id)
        raise HTTPException(status_code=404, detail="Item not found")

    item = items_db[item_id]
    logger.info("Retrieved item: %s", item["name"])
    return item


@app.post("/items/{item_id}/process")
def process_item(item_id: int):
    logger.info("Starting to process item: %s", item_id)

    if item_id not in items_db:
        logger.error("Cannot process non-existent item: %s", item_id)
        raise HTTPException(status_code=404, detail="Item not found")

    delay = random.uniform(0.2, 2.0)
    logger.debug("Processing will take %.2f seconds", delay)
    time.sleep(delay)

    if random.random() < 0.2:
        logger.error("Processing failed for item %s - simulated error", item_id)
        raise HTTPException(status_code=500, detail="Processing failed")

    logger.info("Successfully processed item: %s", item_id)
    return {"item_id": item_id, "status": "processed", "duration": f"{delay:.2f}s"}


@app.get("/slow")
def slow_endpoint():
    delay = random.uniform(1.0, 5.0)
    logger.warning("Slow endpoint called, sleeping for %.2fs", delay)
    time.sleep(delay)
    logger.info("Slow endpoint completed")
    return {"message": "Finally done!", "delay": f"{delay:.2f}s"}


@app.get("/error")
def error_endpoint():
    logger.error("Error endpoint called - this will fail intentionally")
    raise HTTPException(status_code=500, detail="Intentional error for testing")


@app.get("/debug")
def debug_endpoint():
    logger.debug("Debug endpoint called")
    logger.debug("Current items in database: %s", len(items_db))
    logger.debug("Item IDs: %s", list(items_db.keys()))
    logger.info("Debug information generated")
    return {"debug": "Check the logs for debug output"}


@app.get("/random")
def random_endpoint():
    log_type = random.choice(["debug", "info", "warning", "error"])

    if log_type == "debug":
        logger.debug("Random debug message generated")
    elif log_type == "info":
        logger.info("Random info message generated")
    elif log_type == "warning":
        logger.warning("Random warning message generated")
    else:
        logger.error("Random error message generated")

    return {"log_type": log_type, "message": f"Generated a {log_type} log"}