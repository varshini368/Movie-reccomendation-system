import sqlite3

# Users database ki connect avvadam
conn = sqlite3.connect('users.db')
cursor = conn.cursor()

# User accounts table create cheyadam
cursor.execute('''
    CREATE TABLE IF NOT EXISTS user_accounts (
        username TEXT PRIMARY KEY,
        password TEXT
    )
''')

conn.commit()
conn.close()
print("✅ Done Mama! Ippudu login table ready.")