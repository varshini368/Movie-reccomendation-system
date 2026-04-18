import streamlit as st
import pickle
import pandas as pd
import sqlite3
from difflib import get_close_matches

st.set_page_config(page_title="Movie World AI Pro", layout="wide")

# --- 1. DATA LOADING ---
try:
    movies = pd.DataFrame(pickle.load(open('movies_dict.pkl', 'rb')))
    similarity = pickle.load(open('similarity.pkl', 'rb'))
except Exception as e:
    st.error("Files missing! Run trainer.py first.")
    st.stop()

# --- 2. DATABASE SETUP ---
conn = sqlite3.connect("users.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS user_accounts (
    username TEXT PRIMARY KEY,
    password TEXT NOT NULL,
    fav_hero TEXT,
    fav_genre TEXT
)
""")
conn.commit()

# --- 3. SESSION STATE ---
if 'login_status' not in st.session_state: st.session_state.login_status = False
if 'liked' not in st.session_state: st.session_state.liked = []
if 'watchlist' not in st.session_state: st.session_state.watchlist = []
if 'user_ratings' not in st.session_state: st.session_state.user_ratings = {}
if 'username' not in st.session_state: st.session_state.username = ""
if 'u_hero' not in st.session_state: st.session_state.u_hero = ""
if 'u_genre' not in st.session_state: st.session_state.u_genre = ""

# --- 4. COLLABORATIVE RECOMMENDATION ---
def get_collaborative_recs():
    if not st.session_state.liked: return pd.DataFrame()
    sim_scores = []
    for movie_title in st.session_state.liked:
        if movie_title in movies['title'].values:
            idx = movies[movies['title'] == movie_title].index[0]
            sim_scores.extend(list(enumerate(similarity[idx])))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    movie_indices = [i[0] for i in sim_scores if movies.iloc[i[0]].title not in st.session_state.liked]
    return movies.iloc[movie_indices].drop_duplicates().head(4)

# --- 5. ARTIST RECOMMENDATION ---
def get_artist_recommendations(hero_names):
    # hero_names can be a list
    if not isinstance(hero_names, list): hero_names = [hero_names]
    return movies[movies['hero'].isin(hero_names)].head(4)

# --- 6. AI SIMILAR MOVIE RECOMMENDATION ---
def get_ai_recommendations(movie_title):
    try:
        idx = movies[movies['title'] == movie_title].index[0]
        distances = similarity[idx]
        movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:5]
        recommended_movies = []
        for i in movies_list:
            recommended_movies.append(movies.iloc[i[0]])
        return recommended_movies
    except:
        return []

# --- 7. MOVIE CARD COMPONENT ---
def movie_card(m_row, key):
    title = m_row['title']
    p_url = m_row['poster']
    if pd.isna(p_url) or str(p_url).strip() == "" or str(p_url).lower() == "nan":
        p_url = "https://via.placeholder.com/300x450?text=No+Poster"
    
    try: st.image(p_url, use_container_width=True)
    except: st.image("https://via.placeholder.com/300x450?text=Error", use_container_width=True)
        
    st.write(f"*{title}*")
    st.caption(f"👤 {m_row['hero']} | 🎭 {m_row['genre']} | 📺 {m_row['ott']}")
    
    current_star = st.session_state.user_ratings.get(title, "Rate it")
    star = st.selectbox(f"{current_star}", ["⭐","⭐⭐","⭐⭐⭐","⭐⭐⭐⭐","⭐⭐⭐⭐⭐"], key=f"s_{key}_{title}")
    if st.button("Rate", key=f"b_{key}_{title}"):
        st.session_state.user_ratings[title] = star
        st.experimental_rerun()
    
    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("❤️" if title in st.session_state.liked else "🤍", key=f"l_{key}_{title}"):
            if title in st.session_state.liked:
                st.session_state.liked.remove(title)
            else:
                st.session_state.liked.append(title)
            st.experimental_rerun()
        st.write("Like")
    with col_btn2:
        if st.button("🔖" if title in st.session_state.watchlist else "➕", key=f"w_{key}_{title}"):
            if title in st.session_state.watchlist:
                st.session_state.watchlist.remove(title)
            else:
                st.session_state.watchlist.append(title)
            st.experimental_rerun()
        st.write("Add to Watch Later")

# --- 8. LOGIN FORM ---
if not st.session_state.login_status:
    st.title("🎬 Movie World - Login")
    with st.form("login"):
        user = st.text_input("Username")
        password = st.text_input("Password", type="password")
        u_hero = st.multiselect("Favourite Hero(s)?", movies['hero'].unique())
        u_genre = st.selectbox("Favourite Genre?", movies['genre'].unique())
        
        if st.form_submit_button("Enter App"):
            if user and password:
                # Save to database
                try:
                    cursor.execute("INSERT OR REPLACE INTO user_accounts VALUES (?,?,?,?)", (user, password, ",".join(u_hero), u_genre))
                    conn.commit()
                except Exception as e:
                    st.error(f"DB Error: {e}")
                
                st.session_state.login_status = True
                st.session_state.username = user
                st.session_state.u_hero = u_hero
                st.session_state.u_genre = u_genre
                st.experimental_rerun()
            else:
                st.warning("Username and password required!")
else:
    st.sidebar.title(f"👋 {st.session_state.username}")
    choice = st.sidebar.radio("Menu", ["Home", "Search", "Your Activity", "Profile"])
    
    # --- 9. HOME PAGE ---
    if choice == "Home":
        if st.session_state.u_hero:
            st.header("👤 Top Artist Picks")
            artist_recs = get_artist_recommendations(st.session_state.u_hero)
            cols = st.columns(len(artist_recs))
            for idx, (i,row) in enumerate(artist_recs.iterrows()):
                with cols[idx]: movie_card(row, f"artist_{idx}")
        
        st.header("🤖 AI 'More Like This' Suggestions")
        if st.session_state.liked:
            for liked_movie in st.session_state.liked:
                recs = get_ai_recommendations(liked_movie)
                cols = st.columns(len(recs))
                for idx, r in enumerate(recs):
                    with cols[idx]: movie_card(r, f"ai_{idx}")

    # --- 10. SEARCH, ACTIVITY, PROFILE etc. ---
    # (Same logic as before, can add search and activity tabs)

conn.close()