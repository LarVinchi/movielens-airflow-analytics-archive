-- A. Top 10 Movies by Average Rating
SELECT * FROM mart.movie_performance 
ORDER BY avg_rating DESC LIMIT 10;

-- B. Least 10 Movies by Average Rating
SELECT * FROM mart.movie_performance 
ORDER BY avg_rating ASC LIMIT 10;

-- C. Top 5 Genres by Number of Ratings
SELECT * FROM mart.genre_stats 
ORDER BY total_ratings DESC LIMIT 5;

-- D. Least 5 Genres by Number of Ratings
SELECT * FROM mart.genre_stats 
ORDER BY total_ratings ASC LIMIT 5;