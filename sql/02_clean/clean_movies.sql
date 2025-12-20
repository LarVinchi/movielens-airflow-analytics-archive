-- 1. Wipe old table
DROP TABLE IF EXISTS clean.movies CASCADE;

-- 2. Create the table with explicit types
CREATE TABLE clean.movies (
    movie_id INTEGER PRIMARY KEY,
    title TEXT,
    genres TEXT,
    release_year INTEGER
);

-- 3. Insert and Transform from Staging
INSERT INTO clean.movies (movie_id, title, genres, release_year)
SELECT
    CAST(movieid AS INTEGER), 
    title,
    genres,
    -- Extract year while we're at it!
    NULLIF(SUBSTRING(title FROM '\((\d{4})\)'), '')::INTEGER
FROM staging.movies
WHERE movieid IS NOT NULL;

-- 4. Clean up memory for the 32M row join coming next
ANALYZE clean.movies;