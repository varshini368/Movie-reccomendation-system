import pandas as pd
import sqlite3

def refresh_database():
    try:
        df = pd.read_csv('moviess.csv')
        # Headers ni clean cheyadam
        df.columns = [str(c).strip().lower() for c in df.columns]
        
        conn = sqlite3.connect('movies.db')
        # 'replace' valla patha data delete ayyi kothadi vasthundi
        df.to_sql('movies', conn, if_exists='replace', index=False)
        conn.close()
        print("✅ Database Updated! Patha movies poyayi, kothavi vachayi mama.")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    refresh_database()