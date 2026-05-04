import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Config:
    SECRET_KEY = 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(BASE_DIR, "music.db")}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    COVER_FOLDER = os.path.join(UPLOAD_FOLDER, 'covers')
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB
    
    ALLOWED_EXTENSIONS = {'mp3'}
