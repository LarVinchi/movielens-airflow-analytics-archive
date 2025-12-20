SET search_path TO dim, clean, public;
CREATE SCHEMA IF NOT EXISTS dim;

-- 1. Movie Dimension (With Year Extraction)
DROP TABLE IF EXISTS dim.dim_movie CASCADE;
CREATE TABLE dim.dim_movie AS
SELECT
    movie_id,
    title,
    genres,
    -- Extracts the 4-digit year from titles like "Toy Story (1995)"
    NULLIF(SUBSTRING(title FROM '\((\d{4})\)'), '')::INTEGER AS release_year
FROM clean.movies;

ALTER TABLE dim.dim_movie ADD CONSTRAINT pk_dim_movie PRIMARY KEY (movie_id);

-- 2. User Dimension
DROP TABLE IF EXISTS dim.dim_user CASCADE;
CREATE TABLE dim.dim_user AS
SELECT
    user_id
FROM clean.ratings
GROUP BY 1;

ALTER TABLE dim.dim_user ADD CONSTRAINT pk_dim_user PRIMARY KEY (user_id);

-- 3. Date Dimension (Optimized for Time-Series Analysis)
DROP TABLE IF EXISTS dim.dim_date CASCADE;
CREATE TABLE dim.dim_date AS
SELECT
    datum AS date_id,
    datum AS full_date,
    EXTRACT(YEAR FROM datum)::INT AS year,
    EXTRACT(MONTH FROM datum)::INT AS month,
    TO_CHAR(datum, 'Month') AS month_name,
    DATE_TRUNC('month', datum)::DATE AS month_start
FROM generate_series(
    '1995-01-01'::DATE,
    '2030-12-31'::DATE,
    '1 day'::INTERVAL
) AS datum;

ALTER TABLE dim.dim_date ADD CONSTRAINT pk_dim_date PRIMARY KEY (date_id);

-- 4. Final Statistics
ANALYZE dim.dim_movie;
ANALYZE dim.dim_user;
ANALYZE dim.dim_date;

SELECT 'Movies: ' || count(*) FROM dim.dim_movie;
SELECT 'Users: ' || count(*) FROM dim.dim_user;
SELECT 'Dates: ' || count(*) FROM dim.dim_date;