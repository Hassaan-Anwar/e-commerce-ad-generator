from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from prometheus_client import make_asgi_app
import logging
from typing import Optional
import time

# Import our custom metrics
from src.exporter.metrics import REQUEST_COUNT, REQUEST_LATENCY, QUALITY_GAUGE

# Import ML model and data loader
from src.ml.model import get_model
from src.data_ingest.loader import DataLoader

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize data loader and model (lazy loading)
data_loader = DataLoader()
# Load CSV data with 50k+ products
try:
    data_loader.load_csv_data()
    logger.info(f"Loaded {len(data_loader.data)} products from CSV")
except Exception as e:
    logger.error(f"Error loading CSV, using sample data: {e}")
    data_loader.load_sample_data()

class Product(BaseModel):
    title: str = Field(..., description="Product title")
    description: str = Field(..., description="Product description")
    brand: Optional[str] = Field(None, description="Product brand")
    category: Optional[str] = Field(None, description="Product category")
    use_ml_model: bool = Field(False, description="Use ML model (GPT-2) or templates")

class AdCreativeResponse(BaseModel):
    creative: str = Field(..., description="Generated ad creative text")
    quality: float = Field(..., description="Quality score (0-1)")
    model_type: str = Field(..., description="Model type used (ml or template)")

class ProductSample(BaseModel):
    product_id: str
    title: str
    description: str
    category: str
    brand: str
    price: float
    rating: float

app = FastAPI(
    title="Ad Creative Generator API",
    description="Generate AI-powered ad creatives for e-commerce products",
    version="1.0.0"
)

# Mount prometheus metrics endpoint at /metrics
# This exposes all registered metrics in Prometheus format
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok", "service": "ad-creative-generator"}

@app.get("/products/sample", response_model=ProductSample)
def get_sample_product():
    """Get a random sample product from the dataset."""
    try:
        product = data_loader.get_random_product()
        return product
    except Exception as e:
        logger.error(f"Error getting sample product: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving sample product")

@app.get("/products/categories")
def get_categories():
    """Get all available product categories."""
    try:
        categories = data_loader.get_all_categories()
        return {"categories": categories, "count": len(categories)}
    except Exception as e:
        logger.error(f"Error getting categories: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving categories")

@app.post("/predict", response_model=AdCreativeResponse)
def predict(product: Product):
    """
    Generate ad creative for a product.
    
    - **title**: Product title (required)
    - **description**: Product description (required)
    - **brand**: Product brand (optional)
    - **category**: Product category (optional)
    - **use_ml_model**: Use GPT-2 model or templates (default: False for faster response)
    """
    # Increment request counter for every predict call
    REQUEST_COUNT.inc()
    
    # Measure request latency using histogram's time() context manager
    with REQUEST_LATENCY.time():
        try:
            # Get model instance
            model = get_model()
            
            # Generate creative
            creative, quality_score = model.generate(
                title=product.title,
                description=product.description,
                brand=product.brand,
                category=product.category,
                use_ml_model=product.use_ml_model
            )
            
            # Update quality gauge with the model's quality score
            QUALITY_GAUGE.set(quality_score)
            
            model_type = "ml" if product.use_ml_model else "template"
            
            logger.info(f"Generated creative using {model_type} model: quality={quality_score:.2f}")
            
            return {
                "creative": creative,
                "quality": quality_score,
                "model_type": model_type
            }
            
        except Exception as e:
            logger.error(f"Error generating creative: {e}")
            raise HTTPException(status_code=500, detail=f"Error generating ad creative: {str(e)}")
