CREATE SCHEMA IF NOT EXISTS staging;

DROP TABLE IF EXISTS staging.movies;
CREATE TABLE staging.movies (
    movieid TEXT,
    title TEXT,
    genres TEXT
);