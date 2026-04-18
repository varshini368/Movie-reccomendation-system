import streamlit as st
import pandas as pd
import pickle
from difflib import get_close_matches

# --- DATA LOADING ---
try:
    movies = pd.DataFrame(pickle.load(open('movies_dict.pkl', 'rb')))
except:
    st.error("Data load avvaledu mama!")
    st.stop()

# --- SESSION STATE FOR INTERACTION ---
if 'liked' not in st.session_state: st.session_state.liked = []
if 'watchlist' not in st.session_state: st.session_state.watchlist = []

# --- MODULE 4: SEARCH & INTERACTION LOGIC ---

def display_search_module():
    st.title("🔍 Module 4: Search & Interaction")
    
    # 1. Search Bar
    query = st.text_input("Search for a Movie or Hero Name", placeholder="e.g., Pushpa or Prabhas")

    if query:
        # Smart Matching (Fuzzy Search)
        # Titles lo vethukuthundhi
        all_titles = movies['title'].tolist()
        matches = get_close_matches(query, all_titles, n=3, cutoff=0.5)

        if matches:
            st.success(f"Top result for '{query}': **{matches[0]}**")
            # Result display
            movie_row = movies[movies['title'] == matches[0]].iloc[0]
            
            col1, col2 = st.columns([1, 2])
            with col1:
                st.image(movie_row['poster'] if movie_row['poster'] else "https://via.placeholder.com/200", use_container_width=True)
            
            with col2:
                title = movie_row['title']
                st.subheader(title)
                st.write(f"👤 Hero: {movie_row['hero']}")
                st.write(f"🎭 Genre: {movie_row['genre']}")
                
                # --- INTERACTION BUTTONS ---
                c1, c2 = st.columns(2)
                
                # Like Button Logic
                with c1:
                    is_liked = title in st.session_state.liked
                    if st.button("❤️ Liked" if is_liked else "🤍 Like", key="search_like"):
                        if is_liked: st.session_state.liked.remove(title)
                        else: st.session_state.liked.append(title)
                        st.rerun()

                # Watchlist Button Logic
                with c2:
                    in_watch = title in st.session_state.watchlist
                    if st.button("🔖 Added" if in_watch else "➕ Watchlist", key="search_watch"):
                        if in_watch: st.session_state.watchlist.remove(title)
                        else: st.session_state.watchlist.append(title)
                        st.rerun()
        else:
            st.error("Cinema dorakaledhu mama! Spelling okasari check chey.")

    # 2. Activity Summary (Part of Interaction)
    st.divider()
    st.subheader("📝 Your Quick Activity")
    st.write(f"Total Likes: {len(st.session_state.liked)} | Watchlist: {len(st.session_state.watchlist)}")

# --- EXECUTION ---
if __name__ == "__main__":
    display_search_module()