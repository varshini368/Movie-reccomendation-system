import pandas as pd
import sqlite3
import pickle
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

conn = sqlite3.connect('movies.db')
df = pd.read_sql_query("SELECT * FROM movies", conn)
conn.close()

# Recommendation kosam tags create cheyadam
df['tags'] = df['genre'] + " " + df['hero']
cv = CountVectorizer(max_features=5000, stop_words='english')
vectors = cv.fit_transform(df['tags']).toarray()
similarity = cosine_similarity(vectors)

pickle.dump(df.to_dict(), open('movies_dict.pkl', 'wb'))
pickle.dump(similarity, open('similarity.pkl', 'wb'))
print("✅ Training Done! Recommendation engine ready.")