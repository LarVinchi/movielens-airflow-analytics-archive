import pandas as pd
import io
import os
from src.utils.db import get_engine
from src.utils.logging import get_logger
from src.utils.sql_runner import run_sql_file

logger = get_logger(__name__)

DATA_PATH = "data/raw"

def load_table(csv_file, table_name):
    """
    Loads smaller tables (like movies.csv) using the standard pandas to_sql.
    """
    engine = get_engine()
    df = pd.read_csv(csv_file)
    logger.info("Loading %s rows into %s", len(df), table_name)
    df.to_sql(
        table_name,
        engine,
        schema="staging",
        if_exists="replace",
        index=False
    )

def load_ratings_with_copy():
    """
    High-performance load: Streams 32M ratings directly to Postgres using memory buffers.
    This avoids writing a massive temporary file to disk.
    """
    input_file = f"{DATA_PATH}/ratings.csv"
    
    if not os.path.exists(input_file):
        logger.error(f"Source file not found: {input_file}")
        raise FileNotFoundError(f"Missing {input_file}")

    engine = get_engine()
    conn = engine.raw_connection()
    
    logger.info("Streaming ratings directly to Postgres in 1M row chunks...")

    try:
        with conn.cursor() as cur:
            # Step 1: Read the CSV in chunks to keep RAM usage stable
            # usecols and dtype speed up the reading process significantly
            for chunk in pd.read_csv(
                input_file, 
                chunksize=1000000,
                usecols=["userId", "movieId", "rating", "timestamp"],
                dtype={"userId": "int32", "movieId": "int32", "rating": "float32", "timestamp": "int64"}
            ):
                # Step 2: Transform Data (Convert timestamp to datetime)
                chunk["rating_time"] = pd.to_datetime(chunk["timestamp"], unit="s")
                chunk = chunk.drop(columns=["timestamp"])
                
                # Step 3: Write the chunk to an In-Memory string buffer (RAM)
                buffer = io.StringIO()
                chunk.to_csv(buffer, index=False, header=False) 
                buffer.seek(0)
                
                # Step 4: Stream the buffer directly into the staging table
                cur.copy_expert(
                    "COPY staging.ratings (user_id, movie_id, rating, rating_timestamp) FROM STDIN WITH CSV", 
                    buffer
                )
                
        conn.commit()
        logger.info("32M Ratings: Direct Stream Load Completed Successfully!")
        
    except Exception as e:
        conn.rollback()
        logger.error(f"Stream load failed: {e}")
        raise
    finally:
        conn.close()

def run_staging_load():
    """Main entry point for Airflow and Manual runs"""
    logger.info("Starting Staging Load Process (ELT - Load Step)")
    
    # Ensure schema and tables exist
    run_sql_file("sql/01_staging/staging.sql")
    
    # Load Movies (Small)
    load_table(f"{DATA_PATH}/movies.csv", "movies")
    
    # Load Ratings (Massive - 32M rows)
    load_ratings_with_copy()
    
    logger.info("Staging load completed successfully")

if __name__ == "__main__":
    run_staging_load()