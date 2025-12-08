"""
Prometheus metrics definitions for the inference service.

This module defines the custom metrics that will be exposed at /metrics endpoint:
- api_requests_total: Counter for total API requests
- api_latency_seconds: Histogram for request latency distribution
- model_validity_score: Gauge for the model's quality score
"""

from prometheus_client import Counter, Histogram, Gauge

# Counter: Tracks the total number of API requests to /predict endpoint
# Increments by 1 on each request
REQUEST_COUNT = Counter(
    'api_requests_total',
    'Total API requests'
)

# Histogram: Measures the latency distribution of API requests
# Buckets are automatically configured for common latency ranges
REQUEST_LATENCY = Histogram(
    'api_latency_seconds',
    'Latency of API requests'
)

# Gauge: Stores the quality score from the last prediction
# Can be set to any value; useful for monitoring model output quality
QUALITY_GAUGE = Gauge(
    'model_validity_score',
    'Model quality score for last prediction'
)
