from src.data_loader import load_data
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

movies, ratings = load_data()

print("Number of movies:", movies.shape[0])
print("Number of ratings:", ratings.shape[0])

print("Number of users:", ratings['userId'].nunique())
print("Number of movies rated:", ratings['movieId'].nunique())

top_movies = ratings['movieId'].value_counts().head(10)

print("Top rated movies:")
print(top_movies)

# Create user-movie matrix
user_movie_matrix = ratings.pivot_table(
    index='userId',
    columns='movieId',
    values='rating'
)

user_movie_matrix = user_movie_matrix.fillna(0)

print("User-Movie Matrix shape:", user_movie_matrix.shape)

# Calculate similarity between movies
movie_similarity = cosine_similarity(user_movie_matrix.T)

print("Movie similarity matrix shape:", movie_similarity.shape)