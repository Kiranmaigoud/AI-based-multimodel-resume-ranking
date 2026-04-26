import sqlite3
conn = sqlite3.connect('db.sqlite3')
cur = conn.cursor()
cur.execute('''
CREATE TABLE IF NOT EXISTS user_registrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100),
    loginid VARCHAR(100),
    password VARCHAR(100),
    mobile VARCHAR(10),
    email VARCHAR(100),
    locality VARCHAR(100),
    address TEXT,
    city VARCHAR(100),
    state VARCHAR(100),
    status VARCHAR(100) DEFAULT 'waiting'
)
''')
conn.commit()
print('user_registrations table ensured')
conn.close()
