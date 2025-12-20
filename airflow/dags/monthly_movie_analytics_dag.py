from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.email import EmailOperator
from datetime import datetime
from dateutil.relativedelta import relativedelta
from pathlib import Path

# Custom logic imports
from src.extract.extract_movielens import run_extraction
from src.load.load_to_staging import run_staging_load
from src.transform.run_clean_layer import run_clean_layer  # Integrated the SQL runner
from src.analytics.monthly_reports import run_all_analytics
from src.utils.logging import get_logger

logger = get_logger(__name__)

# --- FUNCTIONS ---

def resolve_reporting_window(**context):
    dag_run = context["dag_run"]
    # Allow for manual triggers with custom dates
    if dag_run.conf and "start_month" in dag_run.conf:
        start = f"{dag_run.conf['start_month']}-01"
        end = f"{dag_run.conf['end_month']}-01"
    else:
        # Default to the current Airflow schedule interval
        logical_date = context["data_interval_start"]
        start = logical_date.strftime("%Y-%m-01")
        end = (logical_date + relativedelta(months=1)).strftime("%Y-%m-01")
    return {"start": start, "end": end}

def run_analytics(**context):
    window = context["ti"].xcom_pull(task_ids="resolve_window")
    output_dir = Path("/opt/airflow/data/reports")
    output_dir.mkdir(parents=True, exist_ok=True)

    # This pulls data from the Mart layer we just built
    files = run_all_analytics(
        start_date=window["start"],
        end_date=window["end"],
        output_dir=output_dir
    )
    return [str(f) for f in files]

def get_email(**context):
    return context["dag_run"].conf.get("email", "larryvander580@gmail.com")

# --- DAG DEFINITION ---

with DAG(
    dag_id="monthly_movie_analytics",
    start_date=datetime(2025, 1, 1),
    schedule="0 12 * * *",
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 1},
    tags=["movielens", "analytics", "capstone"],
) as dag:

    extract_data = PythonOperator(
        task_id="extract_data",
        python_callable=run_extraction
    )

    load_staging = PythonOperator(
        task_id="load_staging",
        python_callable=run_staging_load
    )

    # THE BRIDGE: This executes the 02_clean, 03_core, and 04_mart SQL scripts
    transform_data = PythonOperator(
        task_id="transform_data",
        python_callable=run_clean_layer
    )

    resolve_window = PythonOperator(
        task_id="resolve_window",
        python_callable=resolve_reporting_window
    )

    run_analytics_task = PythonOperator(
        task_id="run_analytics",
        python_callable=run_analytics
    )

    get_email_task = PythonOperator(
        task_id="get_email",
        python_callable=get_email
    )

    email_results = EmailOperator(
        task_id="email_results",
        to="{{ ti.xcom_pull(task_ids='get_email') }}",
        subject="MovieLens Analytics Report - {{ ds }}",
        html_content="""
        <h3>MovieLens Monthly Report</h3>
        <p>The automated ELT pipeline has completed successfully.</p>
        <p><b>Reporting Window:</b> {{ ti.xcom_pull(task_ids='resolve_window')['start'] }} to {{ ti.xcom_pull(task_ids='resolve_window')['end'] }}</p>
        <p>Please find the CSV analytics reports attached.</p>
        """,
        files="{{ ti.xcom_pull(task_ids='run_analytics') }}"
    )

    # --- DEPENDENCIES ---
    # Extract -> Load (Staging) -> Transform (Clean/Core/Mart) -> Analytics -> Email
    extract_data >> load_staging >> transform_data >> resolve_window >> run_analytics_task >> get_email_task >> email_results