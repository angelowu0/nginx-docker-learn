import logging
import os

import psycopg2
import psycopg2.extras
from fastapi import FastAPI, HTTPException

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s.%(msecs)03dZ] %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
log = logging.getLogger("inventory-api")

app = FastAPI(title="inventory-api")

DB_CONFIG = {
    "host": os.environ["DB_HOST"],
    "port": int(os.environ.get("DB_PORT", 5432)),
    "user": os.environ["DB_USER"],
    "dbname": os.environ["DB_NAME"],
    "password": os.environ["POSTGRES_PASSWORD"],
}


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


@app.get("/health")
def health():
    try:
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
        finally:
            conn.close()
        return {"status": "ok"}
    except Exception as exc:
        log.warning("health check failed: %s", exc)
        raise HTTPException(status_code=503, detail="db not ready")


@app.get("/inventory/{product_id}")
def get_inventory(product_id: int):
    log.info("GET /inventory/%s", product_id)
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                "SELECT product_id, sku, quantity FROM product_stock WHERE product_id = %s",
                (product_id,),
            )
            row = cur.fetchone()
    finally:
        conn.close()

    if row is None:
        log.info("product %s not found", product_id)
        raise HTTPException(status_code=404, detail="not found")

    log.info("product %s resolved from inventory-db", product_id)
    return dict(row)