-- Initial databases for local Docker bootstrap.
-- Airflow metadata DB is separated from the analytical DWH DB.

CREATE USER airflow WITH PASSWORD 'airflow';
CREATE DATABASE airflow OWNER airflow;
CREATE DATABASE italy_dwh OWNER postgres;
