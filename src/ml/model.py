"""
ML Model for generating ad creatives using transformer-based language models.

Supports multiple approaches:
1. GPT-2 for creative text generation (optional, requires transformers)
2. Template-based generation with ML enhancement
3. Quality scoring using heuristics
"""

import logging
from typing import Dict, Tuple, Optional
import re

logger = logging.getLogger(__name__)

# Optional imports for ML model
try:
    from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logger.warning("Transformers library not available, using template-based generation only")


class AdCreativeGenerator:
    """Generates ad creatives using ML models and templates."""
    
    def __init__(self, model_name: str = "gpt2", use_gpu: bool = False):
        """
        Initialize the ad creative generator.
        
        Args:
            model_name: HuggingFace model name (default: gpt2)
            use_gpu: Whether to use GPU acceleration
        """
        self.model_name = model_name
        self.device = 0 if use_gpu and TRANSFORMERS_AVAILABLE and torch.cuda.is_available() else -1
        self.generator = None
        self.tokenizer = None
        self.model_loaded = False
        
        # Ad creative templates
        self.templates = [
            "Discover {title}! {description} Perfect for those who value quality and style. Limited time offer!",
            "Transform your life with {title}. {description} Don't miss out on this amazing product!",
            "Introducing {title} - your ultimate solution! {description} Order now and experience the difference!",
            "Why choose {title}? {description} Join thousands of satisfied customers today!",
            "Elevate your experience with {title}. {description} Special promotion - Act fast!",
            "🌟 {title} 🌟 {description} Get yours before it's gone!",
            "Looking for quality? Try {title}! {description} Satisfaction guaranteed!",
            "Upgrade to {title} today! {description} Your search ends here!",
        ]
    
    def load_model(self):
        """Load the transformer model for text generation."""
        if not TRANSFORMERS_AVAILABLE:
            logger.warning("Transformers not available, skipping model loading")
            self.model_loaded = False
            return
            
        try:
            logger.info(f"Loading model: {self.model_name}")
            
            # Use a smaller, faster model for inference
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                padding_side='left'
            )
            
            # Set pad token if not available
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            self.generator = pipeline(
                'text-generation',
                model=self.model_name,
                tokenizer=self.tokenizer,
                device=self.device,
                max_length=100,
                do_sample=True,
                temperature=0.8,
                top_p=0.9,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            self.model_loaded = True
            logger.info("Model loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            logger.info("Falling back to template-based generation")
            self.model_loaded = False
    
    def generate_with_template(self, title: str, description: str, 
                              brand: Optional[str] = None,
                              category: Optional[str] = None) -> str:
        """
        Generate ad creative using templates.
        
        Args:
            title: Product title
            description: Product description
            brand: Product brand (optional)
            category: Product category (optional)
            
        Returns:
            Generated ad creative text
        """
        import random
        
        # Select random template
        template = random.choice(self.templates)
        
        # Fill template
        creative = template.format(title=title, description=description)
        
        # Add brand mention if available
        if brand:
            creative += f" By {brand}."
        
        # Add category-specific call-to-action
        cta_map = {
            "Electronics": "Shop the latest tech!",
            "Clothing": "Update your wardrobe!",
            "Sports": "Get active today!",
            "Home & Kitchen": "Make your home better!",
            "Wearables": "Stay connected in style!",
        }
        
        if category and category in cta_map:
            creative += f" {cta_map[category]}"
        
        return creative
    
    def generate_with_model(self, title: str, description: str) -> str:
        """
        Generate ad creative using transformer model.
        
        Args:
            title: Product title
            description: Product description
            
        Returns:
            Generated ad creative text
        """
        if not self.model_loaded:
            self.load_model()
        
        if not self.model_loaded:
            # Fallback to template if model fails
            return self.generate_with_template(title, description)
        
        try:
            # Create prompt for ad generation
            prompt = f"Write a compelling advertisement for: {title}. {description}\n\nAd:"
            
            # Generate text
            result = self.generator(
                prompt,
                max_new_tokens=60,
                num_return_sequences=1,
                truncation=True
            )
            
            # Extract generated text
            generated = result[0]['generated_text']
            
            # Extract only the ad part after "Ad:"
            if "Ad:" in generated:
                ad_text = generated.split("Ad:")[-1].strip()
            else:
                ad_text = generated.replace(prompt, "").strip()
            
            # Clean up the text
            ad_text = self._clean_text(ad_text)
            
            # Ensure it's not too short or too long
            if len(ad_text) < 20:
                return self.generate_with_template(title, description)
            
            return ad_text[:300]  # Limit length
            
        except Exception as e:
            logger.error(f"Error generating with model: {e}")
            return self.generate_with_template(title, description)
    
    def _clean_text(self, text: str) -> str:
        """Clean generated text by removing unwanted characters."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove incomplete sentences at the end
        sentences = text.split('.')
        if sentences[-1].strip() and len(sentences[-1]) < 10:
            text = '.'.join(sentences[:-1]) + '.'
        
        return text.strip()
    
    def calculate_quality_score(self, creative: str, title: str, 
                               description: str) -> float:
        """
        Calculate quality score for generated ad creative.
        
        Uses heuristics like:
        - Length appropriateness
        - Keyword presence
        - Call-to-action presence
        - Sentiment
        
        Args:
            creative: Generated ad creative
            title: Original product title
            description: Original product description
            
        Returns:
            Quality score between 0 and 1
        """
        score = 0.0
        
        # Length check (50-300 characters is good)
        length = len(creative)
        if 50 <= length <= 300:
            score += 0.3
        elif 30 <= length <= 400:
            score += 0.15
        
        # Check if product title is mentioned
        if title.lower() in creative.lower():
            score += 0.2
        
        # Check for call-to-action words
        cta_words = ['buy', 'shop', 'order', 'get', 'discover', 'try', 
                     'join', 'experience', 'transform', 'upgrade']
        if any(word in creative.lower() for word in cta_words):
            score += 0.15
        
        # Check for engaging words
        engaging_words = ['amazing', 'perfect', 'quality', 'best', 'new',
                         'exclusive', 'limited', 'special', 'premium']
        if any(word in creative.lower() for word in engaging_words):
            score += 0.15
        
        # Check for punctuation (makes it more engaging)
        if '!' in creative or '?' in creative:
            score += 0.1
        
        # Check for emojis or special characters
        if any(char in creative for char in ['🌟', '✨', '💫', '⭐']):
            score += 0.1
        
        return min(score, 1.0)  # Cap at 1.0
    
    def generate(self, title: str, description: str, 
                brand: Optional[str] = None,
                category: Optional[str] = None,
                use_ml_model: bool = False) -> Tuple[str, float]:
        """
        Generate ad creative and quality score.
        
        Args:
            title: Product title
            description: Product description
            brand: Product brand (optional)
            category: Product category (optional)
            use_ml_model: Whether to use ML model or templates
            
        Returns:
            Tuple of (creative text, quality score)
        """
        # Generate creative
        if use_ml_model:
            creative = self.generate_with_model(title, description)
        else:
            creative = self.generate_with_template(title, description, brand, category)
        
        # Calculate quality score
        quality = self.calculate_quality_score(creative, title, description)
        
        logger.info(f"Generated creative with quality score: {quality:.2f}")
        
        return creative, quality


# Global model instance (lazy loading)
_model_instance = None


def get_model() -> AdCreativeGenerator:
    """Get or create the global model instance."""
    global _model_instance
    if _model_instance is None:
        _model_instance = AdCreativeGenerator()
    return _model_instance
