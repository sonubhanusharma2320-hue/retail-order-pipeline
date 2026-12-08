from fastapi import FastAPI

from app.api.orders import router as orders_router


app = FastAPI(
    title="Retail Order Pipeline",
    description="Event-driven order processing system",
    version="1.0.0"
)

app.include_router(orders_router)


@app.get("/")
def root():
    return {
        "message": "Retail Order Pipeline is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }