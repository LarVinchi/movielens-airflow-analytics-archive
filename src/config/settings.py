from dotenv import load_dotenv
import os

load_dotenv()

class Settings:
    # os.getenv("KEY", "DEFAULT_VALUE")
    DB_HOST = os.getenv("DB_HOST", "movielens_postgres") 
    DB_PORT = os.getenv("DB_PORT", "5432")
    DB_NAME = os.getenv("DB_NAME", "airflow")
    DB_USER = os.getenv("DB_USER", "airflow")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "airflow")

settings = Settings()