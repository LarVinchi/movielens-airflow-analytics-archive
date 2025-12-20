FROM apache/airflow:2.7.0

# Install system dependencies for Postgres
USER root
RUN apt-get update && apt-get install -y gcc python3-dev libpq-dev && apt-get clean

USER airflow
# Copy requirements or just install the essentials
RUN pip install --no-cache-dir pandas psycopg2-binary python-dateutil

# Ensure Airflow treats the root as a package source
ENV PYTHONPATH="${PYTHONPATH}:/opt/airflow"