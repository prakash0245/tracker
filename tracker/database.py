import sqlite3

conn = sqlite3.connect("fitness.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    email TEXT,
    password TEXT,
    photo TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS fitness(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    height REAL,
    weight REAL,
    activity TEXT,
    bmi REAL,
    status TEXT,
    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS diet(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    meal TEXT,
    food TEXT,
    calories INTEGER,
    protein REAL,
    carbs REAL,
    fats REAL,
    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS workout(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    day TEXT,
    exercise TEXT,
    sets INTEGER,
    reps INTEGER,
    duration INTEGER,
    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()

print("Database created successfully!")