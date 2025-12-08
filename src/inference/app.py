from fastapi import FastAPI
from pydantic import BaseModel
from prometheus_client import make_asgi_app
import time

# Import our custom metrics
from src.exporter.metrics import REQUEST_COUNT, REQUEST_LATENCY, QUALITY_GAUGE

class Product(BaseModel):
    title: str
    description: str

app = FastAPI()

# Mount prometheus metrics endpoint at /metrics
# This exposes all registered metrics in Prometheus format
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/predict")
def predict(product: Product):
    # Increment request counter for every predict call
    REQUEST_COUNT.inc()
    
    # Measure request latency using histogram's time() context manager
    with REQUEST_LATENCY.time():
        # just return a dummy creative for now — real model later
        dummy_output = f"Creative for {product.title}: This product is amazing!"
        quality_score = 0.5
        
        # Update quality gauge with the model's quality score
        QUALITY_GAUGE.set(quality_score)
        
        return {"creative": dummy_output, "quality": quality_score}
