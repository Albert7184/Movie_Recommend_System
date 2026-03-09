from src.data_loader import load_data
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd

movies, ratings = load_data()

movie_titles = dict(zip(movies['movieId'], movies['title']))

user_movie_matrix = ratings.pivot_table(
    index='userId',
    columns='movieId',
    values='rating'
).fillna(0)

movie_similarity = cosine_similarity(user_movie_matrix.T)

movie_similarity_df = pd.DataFrame(
    movie_similarity,
    index=user_movie_matrix.columns,
    columns=user_movie_matrix.columns
)

def recommend_movies(movie_id, n=5):

    similar_scores = movie_similarity_df[movie_id]

    similar_movies = similar_scores.sort_values(ascending=False)

    top_movies = similar_movies.iloc[1:n+1]

    recommendations = []

    for movie_id in top_movies.index:

        title = movie_titles.get(movie_id, "Unknown")

        score = top_movies[movie_id]

        recommendations.append((title, score))

    return recommendations


if __name__ == "__main__":

    movie_id = 1

    recommendations = recommend_movies(movie_id)

    print("Recommended movies:")

    for movie, score in recommendations:
        print(movie, "→ similarity:", round(score,3))