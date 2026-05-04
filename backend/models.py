from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Song(db.Model):
    __tablename__ = 'songs'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False)
    artist = db.Column(db.String(200), default='未知歌手')
    album = db.Column(db.String(200), default='未知专辑')
    duration = db.Column(db.Integer, default=0)
    filename = db.Column(db.String(300), nullable=False, unique=True)
    cover_filename = db.Column(db.String(300), nullable=True)
    lyrics = db.Column(db.Text, nullable=True)
    is_favorite = db.Column(db.Boolean, default=False)
    play_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        minutes = self.duration // 60
        seconds = self.duration % 60
        return {
            'id': self.id,
            'title': self.title,
            'artist': self.artist,
            'album': self.album,
            'duration': self.duration,
            'duration_str': f'{minutes:02d}:{seconds:02d}',
            'filename': self.filename,
            'cover_url': f'/api/songs/{self.id}/cover' if self.cover_filename else None,
            'play_url': f'/api/songs/{self.id}/play',
            'lyrics': self.lyrics,
            'is_favorite': self.is_favorite,
            'play_count': self.play_count,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class PlayRecord(db.Model):
    __tablename__ = 'play_records'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    song_id = db.Column(db.Integer, db.ForeignKey('songs.id'), nullable=False)
    played_at = db.Column(db.DateTime, default=datetime.now)


class Playlist(db.Model):
    __tablename__ = 'playlists'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class PlaylistSong(db.Model):
    __tablename__ = 'playlist_songs'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    playlist_id = db.Column(db.Integer, db.ForeignKey('playlists.id'), nullable=False)
    song_id = db.Column(db.Integer, db.ForeignKey('songs.id'), nullable=False)
    
    __table_args__ = (db.UniqueConstraint('playlist_id', 'song_id', name='uix_playlist_song'),)
