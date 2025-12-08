from fastapi import FastAPI
from pydantic import BaseModel

class Product(BaseModel):
    title: str
    description: str

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/predict")
def predict(product: Product):
    # just return a dummy creative for now — real model later
    dummy_output = f"Creative for {product.title}: This product is amazing!"
    return {"creative": dummy_output, "quality": 0.5}
