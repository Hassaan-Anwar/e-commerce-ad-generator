"""
Data ingestion module for e-commerce products.

Supports multiple data sources:
- CSV files (local or remote)
- Kaggle datasets
- Sample data generation
"""

import pandas as pd
import requests
from typing import List, Dict, Optional
from pathlib import Path
import logging
import os
import re

logger = logging.getLogger(__name__)


class DataLoader:
    """Loads e-commerce product data from various sources."""
    
    # Default CSV file path
    DEFAULT_CSV_PATH = "src/data_ingest/ecommerceDataset.csv"
    
    def __init__(self, data_path: Optional[str] = None):
        """
        Initialize data loader.
        
        Args:
            data_path: Optional path to local CSV file
        """
        self.data_path = data_path or self.DEFAULT_CSV_PATH
        self.data = None
        self.raw_data = None
    
    def load_csv_data(self) -> pd.DataFrame:
        """
        Load data from the CSV file.
        CSV has 2 columns: category and description (product details).
        
        Returns:
            DataFrame with processed product information
        """
        try:
            if not os.path.exists(self.data_path):
                logger.warning(f"CSV file not found at {self.data_path}, using sample data")
                return self.load_sample_data()
            
            # Read CSV - no header, two columns
            self.raw_data = pd.read_csv(self.data_path, header=None, names=['category', 'description'])
            
            logger.info(f"Loaded {len(self.raw_data)} products from CSV")
            
            # Process the data to extract structured information
            processed_products = []
            for idx, row in self.raw_data.iterrows():
                # Extract title from description (first 50 chars or until first period/comma)
                desc = str(row['description'])
                title_match = re.match(r'^([^.,:]+)', desc)
                title = title_match.group(1).strip() if title_match else desc[:50]
                
                # Clean up title
                title = ' '.join(title.split()[:8])  # Take first 8 words max
                
                product = {
                    'product_id': f'P{idx+1:05d}',
                    'title': title,
                    'category': row['category'],
                    'description': desc[:500],  # Limit description length
                    'brand': self._extract_brand(desc),
                    'price': 0.0,  # Not available in CSV
                    'rating': 0.0  # Not available in CSV
                }
                processed_products.append(product)
            
            self.data = pd.DataFrame(processed_products)
            logger.info(f"Processed {len(self.data)} products")
            return self.data
            
        except Exception as e:
            logger.error(f"Error loading CSV: {e}")
            logger.info("Falling back to sample data")
            return self.load_sample_data()
    
    def _extract_brand(self, description: str) -> str:
        """Extract brand name from description if available."""
        # Common brand patterns
        patterns = [
            r'(?:by|from|brand[:\s]+)([A-Z][a-zA-Z0-9\s&]+?)(?:\s*[,\.]|\s+for|\s+with)',
            r'^([A-Z][a-zA-Z0-9&]+)\s+',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description)
            if match:
                brand = match.group(1).strip()
                if len(brand) > 3 and len(brand) < 30:
                    return brand
        
        return "Generic"
    
    def load_sample_data(self) -> pd.DataFrame:
        """
        Load sample e-commerce data.
        Uses built-in sample data if no external source is available.
        
        Returns:
            DataFrame with product information
        """
        # Create sample data for demonstration
        sample_products = [
            {
                "product_id": "P001",
                "title": "Wireless Bluetooth Headphones",
                "category": "Electronics",
                "description": "Premium noise-cancelling wireless headphones with 30-hour battery life",
                "brand": "TechBrand",
                "price": 79.99,
                "rating": 4.5
            },
            {
                "product_id": "P002",
                "title": "Organic Cotton T-Shirt",
                "category": "Clothing",
                "description": "Soft and comfortable 100% organic cotton t-shirt, available in multiple colors",
                "brand": "EcoWear",
                "price": 24.99,
                "rating": 4.2
            },
            {
                "product_id": "P003",
                "title": "Smart Fitness Watch",
                "category": "Wearables",
                "description": "Track your health metrics with heart rate monitor, GPS, and sleep tracking",
                "brand": "FitTech",
                "price": 149.99,
                "rating": 4.7
            },
            {
                "product_id": "P004",
                "title": "Stainless Steel Water Bottle",
                "category": "Home & Kitchen",
                "description": "Insulated water bottle keeps drinks cold for 24h or hot for 12h",
                "brand": "HydroLife",
                "price": 29.99,
                "rating": 4.8
            },
            {
                "product_id": "P005",
                "title": "Yoga Mat with Carrying Strap",
                "category": "Sports",
                "description": "Non-slip eco-friendly yoga mat, 6mm thick with alignment marks",
                "brand": "ZenFit",
                "price": 34.99,
                "rating": 4.4
            },
            {
                "product_id": "P006",
                "title": "LED Desk Lamp",
                "category": "Home & Office",
                "description": "Adjustable LED desk lamp with USB charging port and touch controls",
                "brand": "BrightSpace",
                "price": 39.99,
                "rating": 4.6
            },
            {
                "product_id": "P007",
                "title": "Portable Phone Charger 20000mAh",
                "category": "Electronics",
                "description": "High-capacity power bank with fast charging and dual USB ports",
                "brand": "PowerCore",
                "price": 45.99,
                "rating": 4.5
            },
            {
                "product_id": "P008",
                "title": "Running Shoes",
                "category": "Footwear",
                "description": "Lightweight running shoes with responsive cushioning and breathable mesh",
                "brand": "SpeedRunner",
                "price": 89.99,
                "rating": 4.3
            },
            {
                "product_id": "P009",
                "title": "Coffee Maker with Thermal Carafe",
                "category": "Kitchen Appliances",
                "description": "Programmable coffee maker with 12-cup thermal carafe and auto-shutoff",
                "brand": "BrewMaster",
                "price": 64.99,
                "rating": 4.4
            },
            {
                "product_id": "P010",
                "title": "Backpack for Laptop",
                "category": "Bags & Luggage",
                "description": "Water-resistant backpack with padded laptop compartment up to 15.6 inches",
                "brand": "TravelPro",
                "price": 54.99,
                "rating": 4.6
            }
        ]
        
        self.data = pd.DataFrame(sample_products)
        logger.info(f"Loaded {len(self.data)} sample products")
        return self.data
    
    def load_from_csv(self, file_path: str) -> pd.DataFrame:
        """
        Load data from CSV file.
        
        Args:
            file_path: Path to CSV file (local or URL)
            
        Returns:
            DataFrame with product information
        """
        old_path = self.data_path
        self.data_path = file_path
        result = self.load_csv_data()
        self.data_path = old_path
        return result
    
    def get_product_by_id(self, product_id: str) -> Optional[Dict]:
        """
        Get product by ID.
        
        Args:
            product_id: Product identifier
            
        Returns:
            Product dictionary or None
        """
        if self.data is None:
            self.load_sample_data()
        
        product = self.data[self.data['product_id'] == product_id]
        if not product.empty:
            return product.iloc[0].to_dict()
        return None
    
    def get_random_product(self) -> Dict:
        """
        Get a random product from the dataset.
        
        Returns:
            Product dictionary
        """
        if self.data is None:
            self.load_sample_data()
        
        return self.data.sample(n=1).iloc[0].to_dict()
    
    def get_products_by_category(self, category: str) -> List[Dict]:
        """
        Get all products in a category.
        
        Args:
            category: Product category
            
        Returns:
            List of product dictionaries
        """
        if self.data is None:
            self.load_sample_data()
        
        products = self.data[self.data['category'] == category]
        return products.to_dict('records')
    
    def get_all_categories(self) -> List[str]:
        """
        Get all unique categories.
        
        Returns:
            List of category names
        """
        if self.data is None:
            self.load_sample_data()
        
        return self.data['category'].unique().tolist()


# Kaggle dataset recommendations for future use:
"""
Recommended Kaggle Datasets for E-commerce Ad Generation:

1. Amazon Product Dataset
   - URL: https://www.kaggle.com/datasets/promptcloud/amazon-product-dataset-2020
   - 1000+ products with descriptions, prices, ratings
   
2. Women's E-Commerce Clothing Reviews
   - URL: https://www.kaggle.com/datasets/nicapotato/womens-ecommerce-clothing-reviews
   - 23,000+ reviews with product descriptions
   
3. E-commerce Product Dataset
   - URL: https://www.kaggle.com/datasets/saurabhshahane/ecommerce-text-classification
   - Multiple categories with descriptions

To use Kaggle datasets:
1. Install kaggle: pip install kaggle
2. Setup API credentials: https://www.kaggle.com/docs/api
3. Download: kaggle datasets download -d <dataset-path>
4. Load with: DataLoader().load_from_csv('path/to/file.csv')
"""
