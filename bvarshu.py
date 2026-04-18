import streamlit as st
import pickle
import pandas as pd

# --- LOAD DATA ---
movies = pd.DataFrame(pickle.load(open('movies_dict.pkl', 'rb')))
similarity = pickle.load(open('similarity.pkl', 'rb'))

st.set_page_config(page_title="AI Movie Recommendation", layout="wide")
st.title("🎬 AI Movie Recommendation System")

# --- FUNCTION: RECOMMEND BASED ON MOVIE ---
def recommend(movie):
    try:
        idx = movies[movies['title'] == movie].index[0]
        distances = similarity[idx]
        movies_list = sorted(list(enumerate(distances)), key=lambda x:x[1], reverse=True)[1:6]
        rec_movies = [movies.iloc[i[0]] for i in movies_list]
        return rec_movies
    except:
        return []

# --- TOP ARTIST PICKS ---
st.header("👤 Top Artist Picks")
heroes = st.multiselect("Select Favourite Heroes", movies['hero'].unique() if 'hero' in movies.columns else [])

if heroes:
    hero_movies = movies[movies['hero'].isin(heroes)] if 'hero' in movies.columns else pd.DataFrame()
    
    st.subheader("Movies of Selected Heroes")
    if not hero_movies.empty:
        cols = st.columns(4)
        for i, row in enumerate(hero_movies.head(8).itertuples()):
            with cols[i%4]:
                poster = getattr(row, 'poster', None)
                if not poster or str(poster).lower() == "nan" or poster.strip() == "":
                    poster = "https://via.placeholder.com/300x450?text=No+Poster"
                st.image(poster, use_container_width=True)
                st.write(row.title)

    # --- MUTUAL AI RECOMMENDATIONS BASED ON HEROES ---
    st.subheader("🤖 Mutual AI Recommendations")
    base_indices = []
    for h in heroes:
        if not movies[movies['hero']==h].empty:
            movie_idx = movies[movies['hero']==h].index[0]
            base_indices.append(movie_idx)
    if base_indices:
        scores = similarity[base_indices].mean(axis=0)
        movies_list = sorted(list(enumerate(scores)), key=lambda x:x[1], reverse=True)[1:6]
        cols2 = st.columns(4)
        for i, (idx, _) in enumerate(movies_list):
            row = movies.iloc[idx]
            poster = row['poster'] if 'poster' in movies.columns and row['poster'] else "https://via.placeholder.com/300x450?text=No+Poster"
            with cols2[i%4]:
                st.image(poster, use_container_width=True)
                st.write(row['title'])

# --- GENRE BASED RECOMMENDATION ---
if 'genre' in movies.columns:
    st.header("🎭 Genre Recommendation")
    genres = st.selectbox("Select Genre", movies['genre'].unique())
    genre_movies = movies[movies['genre']==genres]
    if not genre_movies.empty:
        cols3 = st.columns(4)
        for i, row in enumerate(genre_movies.head(8).itertuples()):
            with cols3[i%4]:
                poster = getattr(row, 'poster', None)
                if not poster or str(poster).lower() == "nan" or poster.strip() == "":
                    poster = "https://via.placeholder.com/300x450?text=No+Poster"
                st.image(poster, use_container_width=True)
                st.write(row.title)

# --- AI MOVIE BASED RECOMMENDATION ---
st.header("🤖 AI Movie Recommendation")
selected_movie = st.selectbox("Select Movie", movies['title'].values)
if st.button("Recommend"):
    recommendations = recommend(selected_movie)
    if recommendations:
        cols4 = st.columns(4)
        for i, row in enumerate(recommendations):
            poster = row['poster'] if 'poster' in movies.columns and row['poster'] else "https://via.placeholder.com/300x450?text=No+Poster"
            with cols4[i%4]:
                st.image(poster, use_container_width=True)
                st.write(row['title'])
    else:
        st.warning("No similar movies found.")