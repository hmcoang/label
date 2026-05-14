import sqlite3

conn = sqlite3.connect("history.db")

cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    password TEXT
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sepal_length REAL,
    sepal_width REAL,
    petal_length REAL,
    petal_width REAL,
    result TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')
cursor.execute("SELECT * FROM users WHERE username='admin'")

user = cursor.fetchone()

if not user:
    cursor.execute(
        "INSERT INTO users(username,password) VALUES(?,?)",
        ('admin', '123456')
    )

conn.commit()
conn.close()

print("Đã tạo database!")