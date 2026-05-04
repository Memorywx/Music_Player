import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'music.db')

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# 检查 playlists 表是否存在
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='playlists'")
if not cursor.fetchone():
    cursor.execute('''
        CREATE TABLE playlists (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("Created playlists table")
else:
    print("playlists table already exists")

# 检查 playlist_songs 表是否存在
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='playlist_songs'")
if not cursor.fetchone():
    cursor.execute('''
        CREATE TABLE playlist_songs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            playlist_id INTEGER NOT NULL,
            song_id INTEGER NOT NULL,
            UNIQUE(playlist_id, song_id)
        )
    ''')
    print("Created playlist_songs table")
else:
    print("playlist_songs table already exists")

conn.commit()
conn.close()
print("Migration done!")
