import zipfile
import requests
from pathlib import Path

from src.utils.logging import get_logger

MOVIELENS_URL = "https://files.grouplens.org/datasets/movielens/ml-32m.zip"

RAW_DATA_DIR = Path("data/raw")
ZIP_PATH = RAW_DATA_DIR / "ml-32m.zip"

REQUIRED_FILES = {
    "movies.csv",
    "ratings.csv"
}

logger = get_logger(__name__)

def download_zip():
    """
    Download MovieLens ZIP file if it does not already exist.
    """
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    if ZIP_PATH.exists():
        logger.info("ZIP file already exists. Skipping download.")
        return

    logger.info("Downloading MovieLens dataset...")
    response = requests.get(MOVIELENS_URL, stream=True)
    response.raise_for_status()

    with open(ZIP_PATH, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

    logger.info("Download completed.")

def extract_required_files():
    """
    Extract only required CSV files from ZIP.
    """
    logger.info("Extracting required CSV files...")

    with zipfile.ZipFile(ZIP_PATH, "r") as zip_ref:
        for member in zip_ref.namelist():
            filename = Path(member).name

            if filename in REQUIRED_FILES:
                target_path = RAW_DATA_DIR / filename

                if target_path.exists():
                    logger.info("File %s already exists. Skipping.", filename)
                    continue

                zip_ref.extract(member, RAW_DATA_DIR)
                extracted_path = RAW_DATA_DIR / member
                extracted_path.rename(target_path)

                logger.info("Extracted %s", filename)

    logger.info("Extraction completed.")

def run_extraction():
    """Wrapper function for Airflow to call"""
    logger.info("Starting MovieLens extraction process")
    download_zip()
    extract_required_files()
    logger.info("MovieLens extraction process completed")

if __name__ == "__main__":
    run_extraction()
