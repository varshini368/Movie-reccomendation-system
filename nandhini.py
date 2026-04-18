import streamlit as st
import pandas as pd
import pickle

# --- MODULE 1: USER PROFILE & PREFERENCING ---

def init_user_profile():
    # 1. Page Settings
    st.set_page_config(page_title="Movie World AI Pro", layout="centered")

    # 2. Data Loading (Dropdowns kosam heroes/genres list kavali)
    try:
        movies = pd.DataFrame(pickle.load(open('movies_dict.pkl', 'rb')))
        heroes_list = movies['hero'].unique()
        genres_list = movies['genre'].unique()
    except:
        # Files lekapothe sample data chupisthadhi
        heroes_list = ["Prabhas", "Mahesh Babu", "Allu Arjun", "NTR"]
        genres_list = ["Action", "Drama", "Comedy", "Thriller"]

    # 3. Session State Initialization
    if 'login_status' not in st.session_state:
        st.session_state.login_status = False

    # 4. Login Form Logic
    if not st.session_state.login_status:
        st.title("🎬 Movie World - Login")
        st.subheader("Welcome! Please set up your profile.")
        
        with st.form("user_profile_form"):
            # User Input Fields
            username = st.text_input("Username", placeholder="Enter your name")
            u_hero = st.selectbox("Who is your favorite Hero?", heroes_list)
            u_genre = st.selectbox("What is your favorite Genre?", genres_list)
            
            # Submit Button
            submit_btn = st.form_submit_button("Create Profile & Enter")

            if submit_btn:
                if username.strip() != "":
                    # Preferences save cheskovadam
                    st.session_state.login_status = True
                    st.session_state.username = username
                    st.session_state.u_hero = u_hero
                    st.session_state.u_genre = u_genre
                    st.success(f"Profile created for {username}!")
                    st.rerun()
                else:
                    st.error("Please enter a username to proceed.")
    else:
        # Login ayyaka chupinche temporary screen
        st.title(f"👋 Welcome back, {st.session_state.username}!")
        st.write(f"Your Preferences: **{st.session_state.u_hero}** | **{st.session_state.u_genre}**")
        
        if st.button("Logout & Reset"):
            st.session_state.login_status = False
            st.rerun()

# Script Execution Start
if __name__ == "__main__":
    init_user_profile()