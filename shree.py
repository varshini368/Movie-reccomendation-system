import streamlit as st
import pandas as pd
import pickle

# --- DATA LOADING (Module 2 ki data kaavali kabatti) ---
@st.cache_data

def load_movies():
    """Load movie dataset from pickle or fall back to sample data."""
    try:
        return pd.DataFrame(pickle.load(open('movies_dict.pkl', 'rb')))
    except Exception:
        # fallback sample dataset if pickle missing or corrupted
        data = {
            'title': ['Baahubali', 'Pushpa', 'RRR', 'Sarkaru Vaari Paata'],
            'hero': ['Prabhas', 'Allu Arjun', 'NTR', 'Mahesh Babu'],
            'genre': ['Action', 'Action', 'Drama', 'Action'],
            'poster': ['', '', '', ''],  # Image links
            'ott': ['Netflix', 'Prime', 'Hotstar', 'Prime']
        }
        return pd.DataFrame(data)

movies = load_movies()

# --- MODULE 2: MOVIE INFORMATION & OTT PLATFORM ---
def display_movie_module():
    st.set_page_config(page_title="Movie Module 2 Only", layout="wide")
    st.title("🎬 Module 2: Movie Information & OTT Platforms")
    st.write("Direct ga movies and valla OTT details ikkada chudachu:")

    # sidebar filters
    st.sidebar.header("🔍 Search / Filters")
    search_term = st.sidebar.text_input("Search by title")
    genres = movies['genre'].dropna().unique().tolist() if 'genre' in movies.columns else []
    heroes = movies['hero'].dropna().unique().tolist() if 'hero' in movies.columns else []
    otts = movies['ott'].dropna().unique().tolist() if 'ott' in movies.columns else []

    selected_genres = st.sidebar.multiselect("Genre", genres)
    selected_heroes = st.sidebar.multiselect("Hero", heroes)
    selected_otts = st.sidebar.multiselect("OTT Platform", otts)

    # apply filters
    filtered = movies.copy()
    if search_term:
        filtered = filtered[filtered['title'].str.contains(search_term, case=False, na=False)]
    if selected_genres:
        filtered = filtered[filtered['genre'].isin(selected_genres)]
    if selected_heroes:
        filtered = filtered[filtered['hero'].isin(selected_heroes)]
    if selected_otts:
        filtered = filtered[filtered['ott'].isin(selected_otts)]

    st.write(f"Showing **{len(filtered)}** movies")

    # Movie cards ni grid format lo chupinchadaniki columns
    cols = st.columns(4)

    # paginate results (8 per page)
    page_size = 8
    total_pages = (len(filtered) - 1) // page_size + 1
    page = st.sidebar.number_input("Page", min_value=1, max_value=total_pages, value=1)
    display_df = filtered.iloc[(page-1)*page_size : page*page_size]

    for idx, row in display_df.iterrows():
        with cols[idx % 4]:
            # Poster Handling
            p_url = row.get('poster', '')
            if not p_url or str(p_url).lower() in ["nan", ""]:
                p_url = "https://via.placeholder.com/200x300?text=No+Poster"

            # Displaying Movie Card
            st.image(p_url, use_container_width=True)
            st.subheader(row.get('title', 'Unknown'))
            st.write(f"👤 **Hero:** {row.get('hero','-')}")
            st.write(f"🎭 **Genre:** {row.get('genre','-')}")
            st.success(f"📺 Watch on: {row.get('ott','-')}")
            st.divider()

    # export filtered to CSV if user wants
    if st.sidebar.button("Download filtered list"):
        csv = filtered.to_csv(index=False)
        st.sidebar.download_button("Click to download", data=csv, file_name="filtered_movies.csv")

# --- EXECUTION ---
if __name__ == "__main__":
    display_movie_module()