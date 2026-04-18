import streamlit as st
import pickle
import pandas as pd
from difflib import get_close_matches

st.set_page_config(page_title="Movie World AI Pro", layout="wide")

# --- 1. DATA LOADING ---
@st.cache_data

def load_movies():
    """Return DataFrame loaded from pickle, or abort on failure."""
    try:
        return pd.DataFrame(pickle.load(open('movies_dict.pkl', 'rb')))
    except Exception:
        st.error("Files miss ayyay mama! 'python trainer.py' run chey.")
        st.stop()

@st.cache_data

def load_similarity():
    try:
        return pickle.load(open('similarity.pkl', 'rb'))
    except Exception:
        st.error("Similarity file missing. Run trainer.")
        st.stop()

movies = load_movies()
similarity = load_similarity()

# --- 2. SESSION STATE ---
if 'login_status' not in st.session_state: st.session_state.login_status = False
if 'liked' not in st.session_state: st.session_state.liked = []
if 'watchlist' not in st.session_state: st.session_state.watchlist = []
if 'user_ratings' not in st.session_state: st.session_state.user_ratings = {}

# --- 3. COLLABORATIVE LOGIC ---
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

# --- FUNCTION 1: USER PREFERENCE DATA ACQUISITION ---
def function1_acquire_user_preferences():
    """
    Collects user preferences including ratings, favorite movies, and genres.
    Stores preferences in Streamlit session state.
    Returns: Dictionary with user preferences
    """
    user_prefs = {
        'rated_movies': {},
        'favorite_movies': [],
        'preferred_genres': [],
        'rating_count': 0
    }
    
    # Initialize session state for preferences if not exists
    if 'user_preferences' not in st.session_state:
        st.session_state.user_preferences = user_prefs
    
    return st.session_state.user_preferences

# --- FUNCTION 1A: RATE MOVIES ---
def rate_movie(movie_title, rating):
    """
    Records a user's rating for a specific movie (1-5 stars)
    """
    prefs = function1_acquire_user_preferences()
    prefs['rated_movies'][movie_title] = rating
    prefs['rating_count'] = len(prefs['rated_movies'])
    st.session_state.user_preferences = prefs
    return prefs

# --- FUNCTION 1B: ADD FAVORITE MOVIE ---
def add_favorite_movie(movie_title):
    """
    Adds a movie to user's favorite list
    """
    prefs = function1_acquire_user_preferences()
    if movie_title not in prefs['favorite_movies']:
        prefs['favorite_movies'].append(movie_title)
    st.session_state.user_preferences = prefs
    return prefs

# --- FUNCTION 1C: ADD PREFERRED GENRE ---
def add_preferred_genre(genre):
    """
    Adds a genre to user's preferred genres list
    """
    prefs = function1_acquire_user_preferences()
    if genre not in prefs['preferred_genres']:
        prefs['preferred_genres'].append(genre)
    st.session_state.user_preferences = prefs
    return prefs

# --- FUNCTION 2: MOVIE FEATURE EXTRACTION ---
def function2_extract_movie_features():
    """
    Extracts and organizes movie features for recommendation engine.
    Creates feature vectors from genre and hero information.
    Returns: Dictionary with extracted features
    """
    features = {
        'genres': [],
        'heroes': [],
        'genre_counts': {},
        'hero_counts': {},
        'movie_metadata': {}
    }
    
    try:
        # Extract unique genres and heroes
        if 'genre' in movies.columns:
            features['genres'] = movies['genre'].dropna().unique().tolist()
            features['genre_counts'] = movies['genre'].value_counts().to_dict()
        
        if 'hero' in movies.columns:
            features['heroes'] = movies['hero'].dropna().unique().tolist()
            features['hero_counts'] = movies['hero'].value_counts().to_dict()
        
        # Create metadata for each movie
        for idx, row in movies.iterrows():
            movie_title = row.get('title', f'Movie_{idx}')
            features['movie_metadata'][movie_title] = {
                'genre': row.get('genre', 'Unknown'),
                'hero': row.get('hero', 'Unknown'),
                'ott': row.get('ott', 'Unknown'),
                'index': idx
            }
    except Exception as e:
        pass
    
    return features

# --- FUNCTION 3: ARTIST-BASED SIMILARITY ANALYSIS ---
def function3_artist_similarity_analysis(hero_name):
    """
    Analyzes similarity between artists based on movie patterns.
    Finds movies of same hero and similar heroes.
    Returns: List of similar heroes and their movies
    """
    similar_artists = {
        'hero': hero_name,
        'movies': [],
        'similar_heroes': [],
        'genre_profile': {}
    }
    
    try:
        # Get all movies of this hero
        if 'hero' in movies.columns:
            hero_movies = movies[movies['hero'] == hero_name]
            similar_artists['movies'] = hero_movies['title'].tolist()
            
            # Analyze genres this hero works in
            if not hero_movies.empty and 'genre' in hero_movies.columns:
                similar_artists['genre_profile'] = hero_movies['genre'].value_counts().to_dict()
            
            # Find heroes with similar genre preferences
            if not hero_movies.empty:
                hero_genres = hero_movies['genre'].unique()
                for genre in hero_genres:
                    genre_heroes = movies[movies['genre'] == genre]['hero'].unique()
                    for h in genre_heroes:
                        if h != hero_name and h not in similar_artists['similar_heroes']:
                            similar_artists['similar_heroes'].append(h)
    except Exception as e:
        pass
    
    return similar_artists

# --- FUNCTION 4: RECOMMENDATION ALGORITHM PROCESSING ---
def function4_process_recommendations(base_movie_indices, top_n=5):
    """
    Processes and ranks recommendations using similarity scores.
    Filters and refines based on multiple criteria.
    Returns: Refined list of top recommendations
    """
    processed_recs = {
        'raw_scores': {},
        'ranked_movies': [],
        'scores': []
    }
    
    try:
        if not base_movie_indices:
            return processed_recs
        
        # Calculate aggregate similarity scores
        aggregated_scores = {}
        for idx in base_movie_indices:
            scores = similarity[idx]
            for i, score in enumerate(scores):
                if i not in aggregated_scores:
                    aggregated_scores[i] = 0
                aggregated_scores[i] += score
        
        # Normalize scores
        if aggregated_scores:
            max_score = max(aggregated_scores.values())
            if max_score > 0:
                aggregated_scores = {k: v/max_score for k, v in aggregated_scores.items()}
        
        # Filter out base indices and sort
        filtered_scores = {k: v for k, v in aggregated_scores.items() if k not in base_movie_indices}
        sorted_indices = sorted(filtered_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Get top N recommendations
        top_indices = [idx for idx, _ in sorted_indices[:top_n]]
        top_scores = [score for _, score in sorted_indices[:top_n]]
        
        processed_recs['raw_scores'] = aggregated_scores
        processed_recs['ranked_movies'] = [movies.iloc[i] for i in top_indices if i < len(movies)]
        processed_recs['scores'] = top_scores
    except Exception as e:
        pass
    
    return processed_recs

# --- FUNCTION 5: PERSONALIZED RECOMMENDATION GENERATION ---
def function5_generate_personalized_recommendations():
    """
    Generates personalized recommendations based on user preferences,
    ratings, and viewing history.
    Returns: List of personalized movie recommendations
    """
    personalized = {
        'recommendations': [],
        'reasons': [],
        'confidence_scores': []
    }
    
    try:
        prefs = function1_acquire_user_preferences()
        
        # No preferences yet
        if not prefs['rated_movies'] and not prefs['favorite_movies']:
            return personalized
        
        base_indices = []
        
        # Collect indices from rated movies
        for movie_title in prefs['rated_movies'].keys():
            if movie_title in movies['title'].values:
                idx = movies[movies['title'] == movie_title].index[0]
                base_indices.append(idx)
        
        # Collect indices from favorite movies
        for movie_title in prefs['favorite_movies']:
            if movie_title in movies['title'].values:
                idx = movies[movies['title'] == movie_title].index[0]
                if idx not in base_indices:
                    base_indices.append(idx)
        
        # Process recommendations
        if base_indices:
            processed = function4_process_recommendations(base_indices, top_n=6)
            
            for i, movie_row in enumerate(processed['ranked_movies']):
                personalized['recommendations'].append(movie_row)
                
                # Add reason for recommendation
                reason = "Based on your preferences"
                if 'genre' in movie_row and movie_row['genre'] in prefs['preferred_genres']:
                    reason += " - Matches your favorite genre"
                personalized['reasons'].append(reason)
                
                # Add confidence score
                if i < len(processed['scores']):
                    personalized['confidence_scores'].append(round(processed['scores'][i] * 100, 2))
    
    except Exception as e:
        pass
    
    return personalized

# --- 4. LOGIN ---
if not st.session_state.login_status:
    st.title("🎬 Movie World - Login")
    with st.form("login"):
        user = st.text_input("Username")
        u_hero = st.selectbox("Favourite Hero?", movies['hero'].unique())
        u_genre = st.selectbox("Favourite Genre?", movies['genre'].unique())
        if st.form_submit_button("Enter App"):
            if user:
                st.session_state.login_status, st.session_state.username = True, user
                st.session_state.u_hero, st.session_state.u_genre = u_hero, u_genre
                st.rerun()
            else: st.warning("Username missing!")
else:
    st.sidebar.title(f"👋 {st.session_state.username}")
    choice = st.sidebar.radio("Menu", ["Home", "Search", "Your Activity", "Profile"])

    # --- MOVIE CARD COMPONENT ---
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
            st.rerun()

        # Buttons with Labels
        col_btn1, col_btn2 = st.columns(2)
        
        with col_btn1:
            # Heart icon toggle
            if st.button("❤️" if title in st.session_state.liked else "🤍", key=f"l_{key}_{title}"):
                if title in st.session_state.liked:
                    st.session_state.liked.remove(title)
                else:
                    st.session_state.liked.append(title)
                st.rerun()
            st.write("Like") # Added text label

        with col_btn2:
            # Watchlist icon toggle
            if st.button("🔖" if title in st.session_state.watchlist else "➕", key=f"w_{key}_{title}"):
                if title in st.session_state.watchlist:
                    st.session_state.watchlist.remove(title)
                else:
                    st.session_state.watchlist.append(title)
                st.rerun()
            st.write("Add to Watch Later") # Added text label
    # --- 5. HOME ---
    if choice == "Home":
        if st.session_state.liked:
            st.header("🤝 Based on your Likes")
            c_recs = get_collaborative_recs()
            if not c_recs.empty:
                cols = st.columns(len(c_recs))
                for idx, (i, row) in enumerate(c_recs.iterrows()):
                    with cols[idx]: movie_card(row, "collab")

        st.header("🔥 Trending Movies")
        t_cols = st.columns(4)
        for idx, (i, row) in enumerate(movies.sample(4).iterrows()):
            with t_cols[idx]: movie_card(row, "trend")
            
        st.header(f"✨ For {st.session_state.u_hero} Fans")
        h_movies = movies[movies['hero'] == st.session_state.u_hero].head(4)
        h_cols = st.columns(len(h_movies))
        for idx, (i, row) in enumerate(h_movies.iterrows()):
            with h_cols[idx]: movie_card(row, "h_rec")

    # --- 6. SEARCH / FILTER ---
    elif choice == "Search":
        st.title("🔍 Search & Filter")

        # side filters (only shown when the user opens the pane)
        st.sidebar.header("🔎 Filters")
        search_term = st.sidebar.text_input("Title contains")
        genres = movies['genre'].dropna().unique().tolist() if 'genre' in movies.columns else []
        heroes = movies['hero'].dropna().unique().tolist() if 'hero' in movies.columns else []
        otts = movies['ott'].dropna().unique().tolist() if 'ott' in movies.columns else []

        selected_genres = st.sidebar.multiselect("Genre", genres)
        selected_heroes = st.sidebar.multiselect("Hero", heroes)
        selected_otts = st.sidebar.multiselect("OTT Platform", otts)

        # apply filters to copy of the DataFrame
        filtered = movies.copy()
        if search_term:
            filtered = filtered[filtered['title'].str.contains(search_term, case=False, na=False)]
        if selected_genres:
            filtered = filtered[filtered['genre'].isin(selected_genres)]
        if selected_heroes:
            filtered = filtered[filtered['hero'].isin(selected_heroes)]
        if selected_otts:
            filtered = filtered[filtered['ott'].isin(selected_otts)]

        # if nothing matched and there is an explicit search term, fall back to fuzzy
        if search_term and filtered.empty:
            hero_matches = get_close_matches(search_term, movies['hero'].unique().tolist(), n=1, cutoff=0.6)
            if hero_matches:
                filtered = movies[movies['hero'] == hero_matches[0]]
            else:
                m_matches = get_close_matches(search_term, movies['title'].tolist(), n=1, cutoff=0.4)
                if m_matches:
                    filtered = movies[movies['title'] == m_matches[0]]

        st.write(f"Showing **{len(filtered)}** results")

        if not filtered.empty:
            cols = st.columns(4)
            for idx, (i, row) in enumerate(filtered.iterrows()):
                with cols[idx % 4]:
                    movie_card(row, f"filter_{idx}")

            if st.sidebar.button("Download results"):
                csv = filtered.to_csv(index=False)
                st.sidebar.download_button("Click to download", data=csv, file_name="search_results.csv")
        else:
            st.error("No results found 😕")

    # --- 7. ACTIVITY ---
    elif choice == "Your Activity":
        st.title("📂 Activity Log")
        t1, t2, t3 = st.tabs(["❤️ Liked", "🔖 Watchlist", "⭐ My Ratings"])
        with t1:
            for m in st.session_state.liked: st.success(f"✅ {m}")
        with t2:
            for m in st.session_state.watchlist: st.warning(f"📌 {m}")
        with t3:
            for m, r in st.session_state.user_ratings.items(): st.info(f"*{m}*: {r}")

    # --- 8. PRO PROFILE PAGE ---
    elif choice == "Profile":
        st.title("👤 User Dashboard")
        
        # Profile Header
        col1, col2 = st.columns([1, 3])
        with col1:
            st.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=150)
        with col2:
            st.header(f"Welcome, {st.session_state.username}!")
            st.write(f"🏆 *Membership:* Premium Cinephile")
            st.write(f"🎭 *Preferences:* {st.session_state.u_hero} | {st.session_state.u_genre}")
            
        st.divider()
        
        # Stats Section
        st.subheader("📊 Your Movie Stats")
        k1, k2, k3 = st.columns(3)
        total_rated = len(st.session_state.user_ratings)
        total_liked = len(st.session_state.liked)
        
        k1.metric("Movies Rated", total_rated)
        k2.metric("Watchlist Count", len(st.session_state.watchlist))
        k3.metric("Engagement Level", "Pro" if total_rated > 5 else "Beginner")

        # Progress to next Badge
        st.write("---")
        st.subheader("🎖️ Your Badges")
        if total_rated >= 1:
            st.success("⭐ *First Critic:* Rated at least 1 movie")
        if total_liked >= 3:
            st.warning("🔥 *True Fan:* Liked more than 3 movies")
        if not st.session_state.liked and not st.session_state.user_ratings:
            st.info("Start interacting to earn badges!")

        # Logout Button
        st.sidebar.markdown("---")
        if st.sidebar.button("Log Out"):
            st.session_state.clear()
            st.rerun()