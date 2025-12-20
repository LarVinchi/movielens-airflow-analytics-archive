-- 1. Setup Mart Schema
CREATE SCHEMA IF NOT EXISTS mart;

-- 2. Mart: Monthly Movie Stats
-- This aggregates the 32M rows into a few thousand rows for fast reporting
DROP TABLE IF EXISTS mart.monthly_movie_summary CASCADE;
CREATE TABLE mart.monthly_movie_summary AS
SELECT
    f.movie_id,
    m.title,
    d.year,
    d.month_name,
    COUNT(f.rating) AS total_ratings,
    ROUND(AVG(f.rating), 2) AS avg_rating
FROM fact.fact_ratings f
JOIN dim.dim_movie m ON f.movie_id = m.movie_id
JOIN dim.dim_date d ON f.date_id = d.date_id
GROUP BY f.movie_id, m.title, d.year, d.month_name, d.date_id
ORDER BY d.date_id DESC;

-- 3. Mart: Genre Performance
-- This pre-calculates the genre stats Cupcake wants for her email
DROP TABLE IF EXISTS mart.genre_performance CASCADE;
CREATE TABLE mart.genre_performance AS
SELECT
    genre,
    COUNT(*) AS total_ratings,
    ROUND(AVG(rating), 2) AS avg_rating
FROM fact.fact_ratings f
JOIN dim.dim_movie m ON f.movie_id = m.movie_id
CROSS JOIN LATERAL unnest(string_to_array(m.genres, '|')) AS genre
GROUP BY genre;

-- 4. Optimization
ANALYZE mart.monthly_movie_summary;
ANALYZE mart.genre_performance;