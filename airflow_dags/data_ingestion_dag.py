"""
Data Ingestion DAG - Fetch new product entries and push to feature store

This DAG:
1. Fetches new product data from source (CSV, API, DB)
2. Validates and cleanses the data
3. Extracts features (title, brand, category, etc.)
4. Pushes processed data to feature store
5. Triggers model retraining if data drift detected

Schedule: Daily at 2 AM UTC
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.sensors.filesystem import FileSensor
import pandas as pd
import logging
import os
import json
from pathlib import Path

# Default arguments
default_args = {
    'owner': 'mlops-team',
    'depends_on_past': False,
    'start_date': datetime(2025, 12, 1),
    'email': ['alerts@yourdomain.com'],
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
    'execution_timeout': timedelta(hours=2),
}

# DAG definition
dag = DAG(
    'data_ingestion_pipeline',
    default_args=default_args,
    description='Ingest product data and push to feature store',
    schedule_interval='0 2 * * *',  # Daily at 2 AM
    catchup=False,
    tags=['data', 'ingestion', 'feature-store'],
)


def fetch_new_products(**context):
    """
    Fetch new product entries from data source.
    In production, this would connect to:
    - Cloud storage (S3, GCS, Azure Blob)
    - Database (PostgreSQL, MySQL)
    - External API
    """
    logger = logging.getLogger(__name__)
    logger.info("Fetching new product data...")
    
    # Example: Read from CSV (replace with actual data source)
    data_path = os.getenv('DATA_PATH', '/opt/airflow/data/ecommerceDataset.csv')
    
    try:
        df = pd.read_csv(data_path)
        logger.info(f"Fetched {len(df)} products from {data_path}")
        
        # Get execution date to track incremental loads
        execution_date = context['execution_date']
        logger.info(f"Processing data for execution date: {execution_date}")
        
        # In production: Filter for new/updated records since last run
        # df = df[df['updated_at'] > last_run_timestamp]
        
        # Push data info to XCom for next tasks
        context['ti'].xcom_push(key='raw_data_count', value=len(df))
        context['ti'].xcom_push(key='data_path', value=data_path)
        
        # Save raw data snapshot
        output_path = f"/tmp/raw_products_{execution_date.strftime('%Y%m%d')}.csv"
        df.to_csv(output_path, index=False)
        context['ti'].xcom_push(key='raw_snapshot', value=output_path)
        
        return len(df)
        
    except Exception as e:
        logger.error(f"Error fetching products: {str(e)}")
        raise


def validate_and_cleanse_data(**context):
    """
    Validate data quality and cleanse records.
    - Remove duplicates
    - Handle missing values
    - Validate data types
    - Check for anomalies
    """
    logger = logging.getLogger(__name__)
    logger.info("Validating and cleansing data...")
    
    # Get raw data path from previous task
    raw_snapshot = context['ti'].xcom_pull(key='raw_snapshot', task_ids='fetch_products')
    df = pd.read_csv(raw_snapshot)
    
    initial_count = len(df)
    logger.info(f"Initial record count: {initial_count}")
    
    # Data quality checks
    issues = []
    
    # 1. Remove duplicates
    df_before = len(df)
    df = df.drop_duplicates()
    duplicates_removed = df_before - len(df)
    if duplicates_removed > 0:
        logger.warning(f"Removed {duplicates_removed} duplicate records")
        issues.append(f"duplicates: {duplicates_removed}")
    
    # 2. Handle missing values
    missing_counts = df.isnull().sum()
    if missing_counts.any():
        logger.warning(f"Missing values detected:\n{missing_counts[missing_counts > 0]}")
        # Fill missing descriptions with empty string
        df['description'] = df['description'].fillna('')
        df['category'] = df['category'].fillna('Unknown')
    
    # 3. Validate categories
    valid_categories = ['Household', 'Books', 'Electronics', 'Clothing & Accessories']
    invalid_categories = df[~df['category'].isin(valid_categories)]
    if len(invalid_categories) > 0:
        logger.warning(f"Found {len(invalid_categories)} records with invalid categories")
        df = df[df['category'].isin(valid_categories)]
        issues.append(f"invalid_categories: {len(invalid_categories)}")
    
    # 4. Text length validation
    df = df[df['description'].str.len() > 10]  # Minimum description length
    
    final_count = len(df)
    rejected_count = initial_count - final_count
    
    logger.info(f"Final record count: {final_count}")
    logger.info(f"Rejected records: {rejected_count}")
    
    # Save cleansed data
    execution_date = context['execution_date']
    cleansed_path = f"/tmp/cleansed_products_{execution_date.strftime('%Y%m%d')}.csv"
    df.to_csv(cleansed_path, index=False)
    
    # Push metrics to XCom
    context['ti'].xcom_push(key='cleansed_data_path', value=cleansed_path)
    context['ti'].xcom_push(key='cleansed_count', value=final_count)
    context['ti'].xcom_push(key='rejected_count', value=rejected_count)
    context['ti'].xcom_push(key='quality_issues', value=json.dumps(issues))
    
    return final_count


def extract_features(**context):
    """
    Extract features from product data.
    - Parse product titles
    - Extract brand names
    - Generate embeddings (future)
    - Calculate feature statistics
    """
    logger = logging.getLogger(__name__)
    logger.info("Extracting features from product data...")
    
    cleansed_path = context['ti'].xcom_pull(key='cleansed_data_path', task_ids='validate_data')
    df = pd.read_csv(cleansed_path)
    
    # Feature extraction logic (similar to DataLoader)
    import re
    
    def extract_brand(description):
        """Extract brand from description"""
        brand_patterns = [
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b',  # Capitalized words
            r'\b([A-Z]{2,})\b',  # All caps acronyms
        ]
        for pattern in brand_patterns:
            match = re.search(pattern, description)
            if match:
                return match.group(1)
        return "Generic"
    
    def extract_title(description):
        """Extract title from description (first 8 words)"""
        words = description.split()[:8]
        return ' '.join(words)
    
    # Apply feature extraction
    logger.info("Extracting brands and titles...")
    df['brand'] = df['description'].apply(extract_brand)
    df['title'] = df['description'].apply(extract_title)
    
    # Add feature metadata
    df['feature_extraction_date'] = datetime.now().isoformat()
    df['data_version'] = context['execution_date'].strftime('%Y%m%d')
    
    # Calculate feature statistics
    stats = {
        'total_products': len(df),
        'unique_brands': df['brand'].nunique(),
        'unique_categories': df['category'].nunique(),
        'avg_description_length': df['description'].str.len().mean(),
        'category_distribution': df['category'].value_counts().to_dict(),
    }
    
    logger.info(f"Feature statistics: {json.dumps(stats, indent=2)}")
    
    # Save features
    execution_date = context['execution_date']
    features_path = f"/tmp/features_{execution_date.strftime('%Y%m%d')}.csv"
    df.to_csv(features_path, index=False)
    
    context['ti'].xcom_push(key='features_path', value=features_path)
    context['ti'].xcom_push(key='feature_stats', value=json.dumps(stats))
    
    return len(df)


def push_to_feature_store(**context):
    """
    Push processed features to feature store.
    In production, this would use:
    - Feast
    - Tecton
    - AWS Feature Store
    - Vertex AI Feature Store
    - Custom feature store (Redis, PostgreSQL)
    """
    logger = logging.getLogger(__name__)
    logger.info("Pushing features to feature store...")
    
    features_path = context['ti'].xcom_pull(key='features_path', task_ids='extract_features')
    df = pd.read_csv(features_path)
    
    # Simulate feature store push
    # In production, replace with actual feature store client
    feature_store_path = os.getenv('FEATURE_STORE_PATH', '/opt/airflow/data/feature_store')
    os.makedirs(feature_store_path, exist_ok=True)
    
    execution_date = context['execution_date']
    timestamp = execution_date.strftime('%Y%m%d_%H%M%S')
    
    # Save to feature store (partitioned by date)
    output_path = f"{feature_store_path}/products_{timestamp}.parquet"
    df.to_parquet(output_path, index=False, engine='pyarrow')
    
    logger.info(f"Pushed {len(df)} features to feature store: {output_path}")
    
    # Create/update feature store metadata
    metadata = {
        'ingestion_date': execution_date.isoformat(),
        'record_count': len(df),
        'feature_columns': list(df.columns),
        'data_version': timestamp,
        'storage_path': output_path,
    }
    
    metadata_path = f"{feature_store_path}/metadata_{timestamp}.json"
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    context['ti'].xcom_push(key='feature_store_path', value=output_path)
    context['ti'].xcom_push(key='feature_metadata', value=json.dumps(metadata))
    
    return output_path


def check_data_drift(**context):
    """
    Check for data drift and decide if model retraining is needed.
    Compare current data distribution with previous runs.
    """
    logger = logging.getLogger(__name__)
    logger.info("Checking for data drift...")
    
    feature_stats = json.loads(context['ti'].xcom_pull(key='feature_stats', task_ids='extract_features'))
    
    # In production: Compare with historical statistics
    # For now, simple threshold-based checks
    drift_detected = False
    drift_reasons = []
    
    # Example drift checks
    if feature_stats['total_products'] < 100:
        drift_reasons.append("Low product count")
        drift_detected = True
    
    # Check category distribution changes
    category_dist = feature_stats['category_distribution']
    for category, count in category_dist.items():
        if count < 10:
            drift_reasons.append(f"Low count for category: {category}")
    
    logger.info(f"Drift detected: {drift_detected}")
    if drift_reasons:
        logger.warning(f"Drift reasons: {drift_reasons}")
    
    context['ti'].xcom_push(key='drift_detected', value=drift_detected)
    context['ti'].xcom_push(key='drift_reasons', value=json.dumps(drift_reasons))
    
    return drift_detected


def send_completion_notification(**context):
    """
    Send notification about pipeline completion.
    """
    logger = logging.getLogger(__name__)
    
    # Gather metrics from all tasks
    raw_count = context['ti'].xcom_pull(key='raw_data_count', task_ids='fetch_products')
    cleansed_count = context['ti'].xcom_pull(key='cleansed_count', task_ids='validate_data')
    rejected_count = context['ti'].xcom_pull(key='rejected_count', task_ids='validate_data')
    drift_detected = context['ti'].xcom_pull(key='drift_detected', task_ids='check_drift')
    
    message = f"""
    Data Ingestion Pipeline Completed
    ==================================
    Execution Date: {context['execution_date']}
    
    Metrics:
    - Raw products fetched: {raw_count}
    - Cleansed products: {cleansed_count}
    - Rejected products: {rejected_count}
    - Data drift detected: {drift_detected}
    
    Feature store updated successfully.
    """
    
    logger.info(message)
    
    # In production: Send to Slack, email, PagerDuty, etc.
    # For now, just log
    
    return "notification_sent"


# Define tasks
fetch_products_task = PythonOperator(
    task_id='fetch_products',
    python_callable=fetch_new_products,
    provide_context=True,
    dag=dag,
)

validate_data_task = PythonOperator(
    task_id='validate_data',
    python_callable=validate_and_cleanse_data,
    provide_context=True,
    dag=dag,
)

extract_features_task = PythonOperator(
    task_id='extract_features',
    python_callable=extract_features,
    provide_context=True,
    dag=dag,
)

push_to_feature_store_task = PythonOperator(
    task_id='push_to_feature_store',
    python_callable=push_to_feature_store,
    provide_context=True,
    dag=dag,
)

check_drift_task = PythonOperator(
    task_id='check_drift',
    python_callable=check_data_drift,
    provide_context=True,
    dag=dag,
)

notify_task = PythonOperator(
    task_id='send_notification',
    python_callable=send_completion_notification,
    provide_context=True,
    dag=dag,
)

# Define task dependencies
fetch_products_task >> validate_data_task >> extract_features_task >> push_to_feature_store_task >> check_drift_task >> notify_task
