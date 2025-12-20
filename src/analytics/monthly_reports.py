import pandas as pd
from pathlib import Path
from src.utils.db import get_engine
from src.utils.logging import get_logger
from typing import List

logger = get_logger(__name__)

def run_all_analytics(start_date: str, end_date: str, output_dir: Path) -> List[str]:
    """
    Runs analytics queries against the Mart layer and saves results as CSVs.
    """
    engine = get_engine()
    outputs = []
    
    # We define the queries here to target the Mart tables specifically.
    # This is much faster than scanning 32M rows in the Fact table.
    queries = {
        "top_10_movies": """
            SELECT title, num_ratings, avg_rating 
            FROM mart.movie_performance 
            ORDER BY avg_rating DESC LIMIT 10
        """,
        "genre_popularity": """
            SELECT genre, total_ratings, avg_rating 
            FROM mart.genre_performance 
            ORDER BY total_ratings DESC LIMIT 10
        """,
        "monthly_trending": f"""
            SELECT title, total_ratings, avg_rating 
            FROM mart.monthly_movie_summary 
            WHERE month_name = TO_CHAR(CAST('{start_date}' AS DATE), 'Month')
            ORDER BY total_ratings DESC LIMIT 10
        """
    }

    for name, sql in queries.items():
        logger.info(f"🚀 Running analytics: {name}")

        try:
            # Execute query and load into Dataframe
            df = pd.read_sql(sql, engine)

            # Define filename
            file_name = f"{name}_{start_date.replace('-', '')}.csv"
            output_file = output_dir / file_name
            
            # Save to CSV
            df.to_csv(output_file, index=False)

            logger.info(f"✅ Saved {file_name} ({len(df)} rows)")
            outputs.append(str(output_file))
            
        except Exception as e:
            logger.error(f"Failed to run {name}: {e}")

    return outputs