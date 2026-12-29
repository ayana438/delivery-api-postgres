from fastapi import FastAPI, HTTPException
from app.config import settings
from app.database import Database, DatabaseConnectionError
from app.routes import router as orders_router

app = FastAPI(
    title="Delivery API",
    description="REST API for managing orders and delivery statuses",
    version="0.1.0",
)

app.include_router(orders_router)


@app.get("/health")
def healthcheck():
    db = Database(settings.database_url, connect_timeout=settings.connect_timeout)
    try:
        ok = db.ping()
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail="Database unavailable") from exc
    return {"status": "ok" if ok else "degraded"}