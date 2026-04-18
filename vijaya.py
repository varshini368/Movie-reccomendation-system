import streamlit as st
import pandas as pd

# MODULE 5: SYSTEM EVALUATION
def display_evaluation_module():
    st.title("📊 Module 5: System Evaluation")
    
    # Session state values check
    total_likes = len(st.session_state.get('liked', []))
    total_watchlist = len(st.session_state.get('watchlist', []))
    
    # 1. Metrics
    m1, m2 = st.columns(2)
    m1.metric("Movies Liked ❤️", total_likes)
    m2.metric("Watchlist 🔖", total_watchlist)

    # 2. Activity Chart (Plotly lekunda direct Streamlit chart)
    st.subheader("🎬 User Activity Chart")
    if total_likes > 0 or total_watchlist > 0:
        chart_data = pd.DataFrame({
            'Category': ['Likes', 'Watchlist'],
            'Count': [total_likes, total_watchlist]
        })
        # Plotly badulu idi vaadu, module missing error raadu
        st.bar_chart(data=chart_data, x='Category', y='Count')
    else:
        st.info("Inka data ledhu mama!")

if __name__ == "__main__":
    # Session state init
    if 'liked' not in st.session_state: st.session_state.liked = []
    if 'watchlist' not in st.session_state: st.session_state.watchlist = []
    
    display_evaluation_module()