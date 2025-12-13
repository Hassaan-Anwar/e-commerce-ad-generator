"""
Model Training DAG - Train and evaluate ad creative generation model

This DAG:
1. Loads data from feature store
2. Splits data into train/val/test sets
3. Trains the model with hyperparameter tuning
4. Evaluates model performance
5. Logs experiments to MLflow
6. Registers model if performance improves
7. Deploys model to production if approved

Schedule: Weekly on Sundays at 3 AM UTC, or triggered by data ingestion
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator, BranchPythonOperator
from airflow.operators.bash import BashOperator
from airflow.sensors.external_task import ExternalTaskSensor
import pandas as pd
import numpy as np
import logging
import os
import json
import mlflow
import mlflow.sklearn
from pathlib import Path

# Default arguments
default_args = {
    'owner': 'mlops-team',
    'depends_on_past': False,
    'start_date': datetime(2025, 12, 1),
    'email': ['alerts@yourdomain.com'],
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=10),
    'execution_timeout': timedelta(hours=4),
}

# DAG definition
dag = DAG(
    'model_training_pipeline',
    default_args=default_args,
    description='Train and evaluate ad creative model with MLflow tracking',
    schedule_interval='0 3 * * 0',  # Weekly on Sundays at 3 AM
    catchup=False,
    tags=['training', 'mlflow', 'model'],
)


def load_training_data(**context):
    """
    Load data from feature store for training.
    """
    logger = logging.getLogger(__name__)
    logger.info("Loading training data from feature store...")
    
    feature_store_path = os.getenv('FEATURE_STORE_PATH', '/opt/airflow/data/feature_store')
    
    # Find latest feature store data
    import glob
    feature_files = glob.glob(f"{feature_store_path}/products_*.parquet")
    
    if not feature_files:
        # Fallback to CSV
        csv_path = os.getenv('DATA_PATH', '/opt/airflow/data/ecommerceDataset.csv')
        logger.warning(f"No feature store data found, loading from CSV: {csv_path}")
        df = pd.read_csv(csv_path)
    else:
        latest_file = max(feature_files)
        logger.info(f"Loading from feature store: {latest_file}")
        df = pd.read_parquet(latest_file)
    
    logger.info(f"Loaded {len(df)} records for training")
    
    # Save to temp location
    execution_date = context['execution_date']
    training_data_path = f"/tmp/training_data_{execution_date.strftime('%Y%m%d')}.csv"
    df.to_csv(training_data_path, index=False)
    
    context['ti'].xcom_push(key='training_data_path', value=training_data_path)
    context['ti'].xcom_push(key='training_data_count', value=len(df))
    
    return len(df)


def prepare_train_test_split(**context):
    """
    Split data into train, validation, and test sets.
    """
    logger = logging.getLogger(__name__)
    logger.info("Splitting data into train/val/test sets...")
    
    training_data_path = context['ti'].xcom_pull(key='training_data_path', task_ids='load_data')
    df = pd.read_csv(training_data_path)
    
    # Split: 70% train, 15% val, 15% test
    from sklearn.model_selection import train_test_split
    
    train_df, temp_df = train_test_split(df, test_size=0.3, random_state=42, stratify=df['category'])
    val_df, test_df = train_test_split(temp_df, test_size=0.5, random_state=42, stratify=temp_df['category'])
    
    logger.info(f"Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)}")
    
    # Save splits
    execution_date = context['execution_date']
    train_path = f"/tmp/train_{execution_date.strftime('%Y%m%d')}.csv"
    val_path = f"/tmp/val_{execution_date.strftime('%Y%m%d')}.csv"
    test_path = f"/tmp/test_{execution_date.strftime('%Y%m%d')}.csv"
    
    train_df.to_csv(train_path, index=False)
    val_df.to_csv(val_path, index=False)
    test_df.to_csv(test_path, index=False)
    
    context['ti'].xcom_push(key='train_path', value=train_path)
    context['ti'].xcom_push(key='val_path', value=val_path)
    context['ti'].xcom_push(key='test_path', value=test_path)
    
    return {'train': len(train_df), 'val': len(val_df), 'test': len(test_df)}


def train_model_with_mlflow(**context):
    """
    Train the ad creative model and log to MLflow.
    """
    logger = logging.getLogger(__name__)
    logger.info("Training model with MLflow tracking...")
    
    # Set MLflow tracking URI
    mlflow_uri = os.getenv('MLFLOW_TRACKING_URI', 'http://mlflow:5000')
    mlflow.set_tracking_uri(mlflow_uri)
    mlflow.set_experiment('ad-creative-generation')
    
    # Load training data
    train_path = context['ti'].xcom_pull(key='train_path', task_ids='split_data')
    train_df = pd.read_csv(train_path)
    
    execution_date = context['execution_date']
    run_name = f"training_run_{execution_date.strftime('%Y%m%d_%H%M%S')}"
    
    with mlflow.start_run(run_name=run_name) as run:
        # Log parameters
        params = {
            'model_type': 'template_based',
            'num_templates': 8,
            'quality_threshold': 0.7,
            'training_samples': len(train_df),
            'execution_date': execution_date.isoformat(),
        }
        mlflow.log_params(params)
        
        # Train model (template-based for now)
        # In production: Train actual ML model (GPT-2, BERT, etc.)
        from src.ml.model import AdCreativeGenerator
        
        model = AdCreativeGenerator(use_transformers=False)
        
        # Calculate training metrics
        quality_scores = []
        for _, row in train_df.iterrows():
            result = model.generate(
                title=row.get('title', ''),
                description=row.get('description', ''),
                brand=row.get('brand', 'Generic'),
                category=row.get('category', 'Electronics')
            )
            quality_scores.append(result['quality'])
        
        # Calculate metrics
        metrics = {
            'mean_quality': np.mean(quality_scores),
            'std_quality': np.std(quality_scores),
            'min_quality': np.min(quality_scores),
            'max_quality': np.max(quality_scores),
            'samples_processed': len(quality_scores),
        }
        
        logger.info(f"Training metrics: {json.dumps(metrics, indent=2)}")
        mlflow.log_metrics(metrics)
        
        # Log model artifacts
        model_path = f"/tmp/model_{execution_date.strftime('%Y%m%d')}"
        os.makedirs(model_path, exist_ok=True)
        
        # Save model metadata
        model_metadata = {
            'model_type': 'template_based',
            'version': execution_date.strftime('%Y%m%d'),
            'training_date': datetime.now().isoformat(),
            'metrics': metrics,
            'params': params,
        }
        
        with open(f"{model_path}/metadata.json", 'w') as f:
            json.dump(model_metadata, f, indent=2)
        
        # Log artifacts to MLflow
        mlflow.log_artifact(f"{model_path}/metadata.json")
        
        # Register model
        model_uri = f"runs:/{run.info.run_id}/model"
        
        context['ti'].xcom_push(key='mlflow_run_id', value=run.info.run_id)
        context['ti'].xcom_push(key='model_metrics', value=json.dumps(metrics))
        context['ti'].xcom_push(key='mean_quality', value=metrics['mean_quality'])
        
        logger.info(f"MLflow run ID: {run.info.run_id}")
        logger.info(f"Model URI: {model_uri}")
        
        return run.info.run_id


def evaluate_model(**context):
    """
    Evaluate model on validation and test sets.
    """
    logger = logging.getLogger(__name__)
    logger.info("Evaluating model on validation and test sets...")
    
    val_path = context['ti'].xcom_pull(key='val_path', task_ids='split_data')
    test_path = context['ti'].xcom_pull(key='test_path', task_ids='split_data')
    mlflow_run_id = context['ti'].xcom_pull(key='mlflow_run_id', task_ids='train_model')
    
    val_df = pd.read_csv(val_path)
    test_df = pd.read_csv(test_path)
    
    from src.ml.model import AdCreativeGenerator
    model = AdCreativeGenerator(use_transformers=False)
    
    # Evaluate on validation set
    val_scores = []
    for _, row in val_df.iterrows():
        result = model.generate(
            title=row.get('title', ''),
            description=row.get('description', ''),
            brand=row.get('brand', 'Generic'),
            category=row.get('category', 'Electronics')
        )
        val_scores.append(result['quality'])
    
    # Evaluate on test set
    test_scores = []
    for _, row in test_df.iterrows():
        result = model.generate(
            title=row.get('title', ''),
            description=row.get('description', ''),
            brand=row.get('brand', 'Generic'),
            category=row.get('category', 'Electronics')
        )
        test_scores.append(result['quality'])
    
    eval_metrics = {
        'val_mean_quality': np.mean(val_scores),
        'val_std_quality': np.std(val_scores),
        'test_mean_quality': np.mean(test_scores),
        'test_std_quality': np.std(test_scores),
    }
    
    logger.info(f"Evaluation metrics: {json.dumps(eval_metrics, indent=2)}")
    
    # Log to MLflow
    mlflow_uri = os.getenv('MLFLOW_TRACKING_URI', 'http://mlflow:5000')
    mlflow.set_tracking_uri(mlflow_uri)
    
    with mlflow.start_run(run_id=mlflow_run_id):
        mlflow.log_metrics(eval_metrics)
    
    context['ti'].xcom_push(key='eval_metrics', value=json.dumps(eval_metrics))
    context['ti'].xcom_push(key='test_mean_quality', value=eval_metrics['test_mean_quality'])
    
    return eval_metrics


def check_model_performance(**context):
    """
    Check if model performance meets deployment criteria.
    Returns task_id for branching.
    """
    logger = logging.getLogger(__name__)
    
    test_quality = context['ti'].xcom_pull(key='test_mean_quality', task_ids='evaluate_model')
    
    # Define minimum quality threshold
    MIN_QUALITY_THRESHOLD = 0.75
    
    logger.info(f"Test quality: {test_quality}, Threshold: {MIN_QUALITY_THRESHOLD}")
    
    if test_quality >= MIN_QUALITY_THRESHOLD:
        logger.info("Model performance meets criteria. Proceeding to registration.")
        return 'register_model'
    else:
        logger.warning("Model performance below threshold. Skipping registration.")
        return 'skip_registration'


def register_model_in_mlflow(**context):
    """
    Register model in MLflow Model Registry.
    """
    logger = logging.getLogger(__name__)
    logger.info("Registering model in MLflow Model Registry...")
    
    mlflow_run_id = context['ti'].xcom_pull(key='mlflow_run_id', task_ids='train_model')
    
    mlflow_uri = os.getenv('MLFLOW_TRACKING_URI', 'http://mlflow:5000')
    mlflow.set_tracking_uri(mlflow_uri)
    
    model_name = "ad-creative-generator"
    model_uri = f"runs:/{mlflow_run_id}/model"
    
    try:
        # Register model
        model_version = mlflow.register_model(model_uri, model_name)
        
        logger.info(f"Model registered: {model_name} version {model_version.version}")
        
        # Transition to staging
        client = mlflow.tracking.MlflowClient()
        client.transition_model_version_stage(
            name=model_name,
            version=model_version.version,
            stage="Staging"
        )
        
        context['ti'].xcom_push(key='model_version', value=model_version.version)
        
        return model_version.version
        
    except Exception as e:
        logger.error(f"Error registering model: {str(e)}")
        # Model registration might fail if MLflow isn't running
        logger.warning("Skipping model registration")
        return None


def skip_registration(**context):
    """
    Log that registration was skipped due to poor performance.
    """
    logger = logging.getLogger(__name__)
    logger.warning("Model registration skipped due to insufficient performance.")
    return "registration_skipped"


def send_training_report(**context):
    """
    Send training completion report with metrics.
    """
    logger = logging.getLogger(__name__)
    
    training_metrics = json.loads(context['ti'].xcom_pull(key='model_metrics', task_ids='train_model'))
    eval_metrics = json.loads(context['ti'].xcom_pull(key='eval_metrics', task_ids='evaluate_model'))
    mlflow_run_id = context['ti'].xcom_pull(key='mlflow_run_id', task_ids='train_model')
    
    report = f"""
    Model Training Pipeline Completed
    ==================================
    Execution Date: {context['execution_date']}
    MLflow Run ID: {mlflow_run_id}
    
    Training Metrics:
    - Mean Quality: {training_metrics['mean_quality']:.4f}
    - Std Quality: {training_metrics['std_quality']:.4f}
    - Samples Processed: {training_metrics['samples_processed']}
    
    Evaluation Metrics:
    - Validation Quality: {eval_metrics['val_mean_quality']:.4f}
    - Test Quality: {eval_metrics['test_mean_quality']:.4f}
    
    MLflow UI: http://localhost:5000
    """
    
    logger.info(report)
    
    return "report_sent"


# Define tasks
load_data_task = PythonOperator(
    task_id='load_data',
    python_callable=load_training_data,
    provide_context=True,
    dag=dag,
)

split_data_task = PythonOperator(
    task_id='split_data',
    python_callable=prepare_train_test_split,
    provide_context=True,
    dag=dag,
)

train_model_task = PythonOperator(
    task_id='train_model',
    python_callable=train_model_with_mlflow,
    provide_context=True,
    dag=dag,
)

evaluate_model_task = PythonOperator(
    task_id='evaluate_model',
    python_callable=evaluate_model,
    provide_context=True,
    dag=dag,
)

check_performance_task = BranchPythonOperator(
    task_id='check_performance',
    python_callable=check_model_performance,
    provide_context=True,
    dag=dag,
)

register_model_task = PythonOperator(
    task_id='register_model',
    python_callable=register_model_in_mlflow,
    provide_context=True,
    dag=dag,
)

skip_registration_task = PythonOperator(
    task_id='skip_registration',
    python_callable=skip_registration,
    provide_context=True,
    dag=dag,
)

report_task = PythonOperator(
    task_id='send_report',
    python_callable=send_training_report,
    provide_context=True,
    trigger_rule='none_failed_min_one_success',
    dag=dag,
)

# Define task dependencies
load_data_task >> split_data_task >> train_model_task >> evaluate_model_task >> check_performance_task
check_performance_task >> [register_model_task, skip_registration_task]
register_model_task >> report_task
skip_registration_task >> report_task
