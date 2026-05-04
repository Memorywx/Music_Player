import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'music.db')

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# 检查 play_count 列是否存在
cursor.execute("PRAGMA table_info(songs)")
columns = [col[1] for col in cursor.fetchall()]

if 'play_count' not in columns:
    cursor.execute("ALTER TABLE songs ADD COLUMN play_count INTEGER DEFAULT 0")
    print("Added play_count column")
else:
    print("play_count column already exists")

# 检查 play_records 表是否存在
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='play_records'")
if not cursor.fetchone():
    cursor.execute('''
        CREATE TABLE play_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            song_id INTEGER NOT NULL,
            played_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("Created play_records table")
else:
    print("play_records table already exists")

conn.commit()
conn.close()
print("Migration done!")
