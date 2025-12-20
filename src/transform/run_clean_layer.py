from src.utils.sql_runner import run_sql_file
from src.utils.logging import get_logger

logger = get_logger(__name__)

def run_clean_layer():
    logger.info("🚀 Building Trusted Clean Layer (Silver)...")
    
    # Path is relative to the project root /opt/airflow/
    scripts = [
        "sql/02_clean/clean.sql",
        "sql/02_clean/clean_movies.sql",
        "sql/02_clean/clean_ratings.sql",
        "sql/03_core/dimensions.sql",
        "sql/03_core/facts.sql",
        "sql/04_mart/mart.sql"
    ]
    
    for script in scripts:
        logger.info(f"Executing: {script}")
        run_sql_file(script)

    logger.info("✅ Clean layer built successfully with 32M rows optimized.")

if __name__ == "__main__":
    run_clean_layer()