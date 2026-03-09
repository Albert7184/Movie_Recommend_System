import pandas as pd
import streamlit as st

@st.cache_data

def load_data():

    movies = pd.read_csv("data/movies.csv")

    ratings = pd.read_csv("data/ratings.csv")

    return movies, ratings

if __name__ == "__main__":

    movies, ratings = load_data()

    print(movies.head())
    print(ratings.head())