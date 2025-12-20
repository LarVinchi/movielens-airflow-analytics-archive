SET search_path TO clean, staging, public;

CREATE SCHEMA IF NOT EXISTS clean;

DROP TABLE IF EXISTS clean.ratings CASCADE;

CREATE TABLE clean.ratings AS
SELECT
    CAST(userid AS INTEGER) AS user_id,
    CAST(movieid AS INTEGER) AS movie_id,
    CAST(rating AS NUMERIC(3,1)) AS rating,
    -- This converts the Unix number to a real Postgres Timestamp
    TO_TIMESTAMP(rating_timestamp) AS rating_at
FROM staging.ratings;

CREATE INDEX idx_ratings_user_id ON clean.ratings(user_id);
CREATE INDEX idx_ratings_movie_id ON clean.ratings(movie_id);