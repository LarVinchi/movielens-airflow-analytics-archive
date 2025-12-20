from sqlalchemy import text
import logging

logger = logging.getLogger(__name__)

def run_sql_file(file_path):
    engine = get_engine()
    if not file_path.startswith('/'):
        file_path = f"/opt/airflow/{file_path}"

    logger.info(f"Executing SQL file: {file_path}")
    
    with open(file_path, 'r') as f:
        # We execute the whole file as a single block to handle 
        # complex dependencies better than splitting by ';'
        query = f.read().strip()
    
    if not query:
        return

    try:
        # Use a standard connection and commit explicitly
        with engine.connect() as conn:
            transaction = conn.begin()
            try:
                conn.execute(text(query))
                transaction.commit()
                logger.info(f"Successfully committed {file_path}")
            except Exception as e:
                transaction.rollback()
                raise e
    except Exception as e:
        logger.error(f"Failed to execute SQL file {file_path}: {e}")
        raise