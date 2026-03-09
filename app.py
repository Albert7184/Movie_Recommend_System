import streamlit as st
import requests
from src.recommend import recommend_movies
from src.data_loader import load_data

st.set_page_config(layout="wide")

st.markdown("""
<style>

/* Background giống Netflix */
.stApp{
    background-color:#141414;
    color:white;
}

/* Title màu trắng */
h1,h2,h3,h4{
    color:white;
}

/* Poster style */
img{
    border-radius:10px;
    transition:0.3s;
}

/* Hover zoom giống Netflix */
img:hover{
    transform:scale(1.08);
}

/* Button style */
button{
    background-color:#E50914 !important;
    color:white !important;
    border:none !important;
    border-radius:6px !important;
}

/* Selectbox style */
div[data-baseweb="select"]{
    background-color:#222;
    color:white;
}

</style>
""", unsafe_allow_html=True)

API_KEY = st.secrets["API_KEY"]

# ---------------- CLEAN TITLE ----------------

def clean_title(title):
    return title.split("(")[0].strip()

# ---------------- API ----------------

@st.cache_data(ttl=3600)
def search_movie(title):

    title=clean_title(title)

    url=f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={title}"

    r=requests.get(url)

    if r.status_code!=200:
        return None

    data=r.json()

    if "results" in data and len(data["results"])>0:
        return data["results"][0]

    return None


@st.cache_data(ttl=3600)
def get_movie_details(movie_id):

    url=f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&append_to_response=credits"

    return requests.get(url).json()


@st.cache_data
def fetch_poster(title):

    movie=search_movie(title)

    if movie and movie.get("poster_path"):
        return "https://image.tmdb.org/t/p/w500"+movie["poster_path"]

    return None

@st.cache_data(ttl=3600)
def get_trending_movies():

    url=f"https://api.themoviedb.org/3/trending/movie/week?api_key={API_KEY}"

    data=requests.get(url).json()

    movies=[]

    if "results" in data:

        for m in data["results"][:6]:
            movies.append(m["title"])

    return movies


# ---------------- SESSION ----------------

if "selected_movie_id" not in st.session_state:
    st.session_state.selected_movie_id=None


# ---------------- LOAD DATA ----------------

movies,ratings=load_data()

movie_list=movies["title"].tolist()

st.title("🎬 Netflix Style Movie Recommender")

selected_movie=st.selectbox("Search Movie",movie_list)

movie_data=search_movie(selected_movie)

# =========================
# HERO MOVIE
# =========================

if movie_data:

    poster="https://image.tmdb.org/t/p/w500"+movie_data["poster_path"]

    col1,col2=st.columns([1,2])

    with col1:
        st.image(poster,width=300)

        if st.button("🎬 View Detail"):
            st.session_state.selected_movie_id=movie_data["id"]

    with col2:

        details=get_movie_details(movie_data["id"])

        st.header(details["title"])

        year=details["release_date"][:4]
        genres=", ".join([g["name"] for g in details["genres"]])

        st.write("📅 Year:",year)
        st.write("🎭 Genre:",genres)
        st.write("⭐ Rating:",details["vote_average"])

        st.write("📖 Overview:")
        st.write(details["overview"])


# =========================
# TRENDING
# =========================

st.subheader("🔥 Trending Movies")

trending=get_trending_movies()

cols=st.columns(len(trending))

for i,title in enumerate(trending):

    poster=fetch_poster(title)

    with cols[i]:

        if poster:
            st.image(poster)

        if st.button("Detail",key=f"trend{i}"):

            movie=search_movie(title)

            if movie and "id" in movie:
                st.session_state.selected_movie_id=movie["id"]


# =========================
# RECOMMENDED
# =========================

st.subheader("🎯 Recommended For You")

movie_id=movies[movies["title"]==selected_movie]["movieId"].values[0]

with st.spinner("Loading recommendations..."):
    recs = recommend_movies(movie_id)[:5]

cols=st.columns(5)

for i,(movie,score) in enumerate(recs):

    poster=fetch_poster(movie)

    with cols[i]:

        if poster:
            st.image(poster)

        if st.button("Detail",key=f"rec{i}"):

            m=search_movie(movie)

            if m and "id" in m:
                st.session_state.selected_movie_id=m["id"]


# =========================
# MOVIE DETAIL PANEL
# =========================

if st.session_state.selected_movie_id:

    details=get_movie_details(st.session_state.selected_movie_id)

    st.divider()

    st.header("🎬 Movie Detail")

    poster="https://image.tmdb.org/t/p/w500"+details["poster_path"]

    col1,col2=st.columns([1,2])

    with col1:
        st.image(poster)

    with col2:

        st.title(details["title"])

        year=details["release_date"][:4]

        genres=", ".join([g["name"] for g in details["genres"]])

        runtime=details["runtime"]

        cast=[c["name"] for c in details["credits"]["cast"][:5]]

        st.write("🎭 Actors:",", ".join(cast))
        st.write("📅 Year:",year)
        st.write("🎬 Genre:",genres)
        st.write("⏱ Runtime:",runtime,"minutes")

        st.write("📖 Story:")
        st.write(details["overview"])

