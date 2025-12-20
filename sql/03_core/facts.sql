-- 1. Setup Schema
CREATE SCHEMA IF NOT EXISTS fact;

-- 2. Drop and Recreate for Idempotency
DROP TABLE IF EXISTS fact.fact_ratings CASCADE;

-- 3. Create and Populate Fact Table
-- We join to dim_date on the DATE to get the optimized integer date_id
-- We use a 'Direct Insert' approach for maximum performance
SET search_path TO dim, clean, public;
CREATE TABLE fact.fact_ratings AS
SELECT
    r.user_id,
    r.movie_id,
    d.date_id,
    r.rating,
    r.rating_at
FROM clean.ratings r
INNER JOIN dim.dim_date d ON DATE(r.rating_at) = d.full_date;

-- 4. Add Primary Key (Ensures no duplicate ratings for user/movie/time)
ALTER TABLE fact.fact_ratings 
ADD CONSTRAINT pk_fact_ratings PRIMARY KEY (user_id, movie_id, rating_timestamp);

-- 5. Add Foreign Keys (The 'Glue' of the Star Schema)
ALTER TABLE fact.fact_ratings 
ADD CONSTRAINT fk_fact_user FOREIGN KEY (user_id) REFERENCES dim.dim_user (user_id);

ALTER TABLE fact.fact_ratings 
ADD CONSTRAINT fk_fact_movie FOREIGN KEY (movie_id) REFERENCES dim.dim_movie (movie_id);

ALTER TABLE fact.fact_ratings 
ADD CONSTRAINT fk_fact_date FOREIGN KEY (date_id) REFERENCES dim.dim_date (date_id);

-- 6. High-Performance Indexing
-- These indexes make Cupcake's "Monthly Top 10" reports run in milliseconds
CREATE INDEX idx_fact_ratings_movie ON fact.fact_ratings (movie_id);
CREATE INDEX idx_fact_ratings_date_id ON fact.fact_ratings (date_id);

-- 7. Update Statistics for Query Planner
ANALYZE fact.fact_ratings;

-- Verification
SELECT 'Total Ratings Loaded: ' || COUNT(*) FROM fact.fact_ratings;