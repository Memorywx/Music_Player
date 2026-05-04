import os
import requests
from flask import Blueprint, request, jsonify, send_from_directory, current_app
from models import db, Song, PlayRecord, Playlist, PlaylistSong
from utils import allowed_file, generate_filename, parse_metadata, save_cover

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/songs', methods=['GET'])
def get_songs():
    keyword = request.args.get('keyword', '').strip()
    query = Song.query
    
    if keyword:
        query = query.filter(
            db.or_(
                Song.title.contains(keyword),
                Song.artist.contains(keyword)
            )
        )
    
    songs = query.order_by(Song.created_at.desc()).all()
    return jsonify({
        'code': 200,
        'data': [s.to_dict() for s in songs],
        'total': len(songs)
    })

@api_bp.route('/songs/<int:song_id>', methods=['GET'])
def get_song(song_id):
    song = Song.query.get(song_id)
    if not song:
        return jsonify({'code': 404, 'message': '歌曲不存在'}), 404
    return jsonify({'code': 200, 'data': song.to_dict()})

@api_bp.route('/songs', methods=['POST'])
def upload_song():
    if 'file' not in request.files:
        return jsonify({'code': 400, 'message': '没有文件'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'code': 400, 'message': '文件名为空'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'code': 400, 'message': '仅支持 MP3 格式'}), 400
    
    upload_folder = current_app.config['UPLOAD_FOLDER']
    cover_folder = current_app.config['COVER_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)
    os.makedirs(cover_folder, exist_ok=True)
    
    filename = generate_filename(file.filename)
    filepath = os.path.join(upload_folder, filename)
    file.save(filepath)
    
    # 解析元数据（时长、封面、ID3标签）
    meta = parse_metadata(filepath)
    
    # 优先使用用户手动填写的信息，其次用ID3标签，最后用文件名
    title = request.form.get('title', '').strip() or meta['title'] or os.path.splitext(file.filename)[0]
    artist = request.form.get('artist', '').strip() or meta['artist'] or '未知歌手'
    album = request.form.get('album', '').strip() or meta['album'] or '未知专辑'
    
    # 保存封面
    cover_filename = save_cover(meta['cover_data'], cover_folder)
    
    song = Song(
        title=title,
        artist=artist,
        album=album,
        duration=meta['duration'],
        filename=filename,
        cover_filename=cover_filename
    )
    db.session.add(song)
    db.session.commit()
    
    return jsonify({
        'code': 200,
        'message': '上传成功',
        'data': song.to_dict()
    })

@api_bp.route('/songs/<int:song_id>/play', methods=['GET'])
def play_song(song_id):
    song = Song.query.get(song_id)
    if not song:
        return jsonify({'code': 404, 'message': '歌曲不存在'}), 404
    
    upload_folder = current_app.config['UPLOAD_FOLDER']
    return send_from_directory(upload_folder, song.filename)

@api_bp.route('/songs/<int:song_id>/cover', methods=['GET'])
def get_cover(song_id):
    song = Song.query.get(song_id)
    cover_folder = current_app.config['COVER_FOLDER']
    
    if song and song.cover_filename:
        cover_path = os.path.join(cover_folder, song.cover_filename)
        if os.path.exists(cover_path):
            return send_from_directory(cover_folder, song.cover_filename)
    
    # 返回默认封面
    default_cover = os.path.join(current_app.root_path, 'static', 'default_cover.png')
    if os.path.exists(default_cover):
        return send_from_directory(os.path.dirname(default_cover), 'default_cover.png')
    
    return jsonify({'code': 404, 'message': '封面不存在'}), 404

@api_bp.route('/songs/<int:song_id>', methods=['DELETE'])
def delete_song(song_id):
    song = Song.query.get(song_id)
    if not song:
        return jsonify({'code': 404, 'message': '歌曲不存在'}), 404
    
    upload_folder = current_app.config['UPLOAD_FOLDER']
    cover_folder = current_app.config['COVER_FOLDER']
    
    # 删除文件
    try:
        filepath = os.path.join(upload_folder, song.filename)
        if os.path.exists(filepath):
            os.remove(filepath)
        
        if song.cover_filename:
            cover_path = os.path.join(cover_folder, song.cover_filename)
            if os.path.exists(cover_path):
                os.remove(cover_path)
    except Exception as e:
        print(f"删除文件出错: {e}")
    
    db.session.delete(song)
    db.session.commit()
    
    return jsonify({'code': 200, 'message': '删除成功'})

@api_bp.route('/songs/<int:song_id>/play-record', methods=['POST'])
def record_play(song_id):
    """记录一次播放"""
    song = Song.query.get(song_id)
    if not song:
        return jsonify({'code': 404, 'message': '歌曲不存在'}), 404
    
    song.play_count += 1
    record = PlayRecord(song_id=song_id)
    db.session.add(record)
    db.session.commit()
    
    return jsonify({'code': 200, 'message': '记录成功'})

@api_bp.route('/stats', methods=['GET'])
def get_stats():
    """获取播放统计"""
    # 总播放次数
    total_plays = db.session.query(db.func.count(PlayRecord.id)).scalar() or 0
    
    # 播放次数最多的歌曲 Top 10
    top_songs = Song.query.order_by(Song.play_count.desc()).limit(10).all()
    
    # 歌手分布
    artist_stats = db.session.query(
        Song.artist,
        db.func.sum(Song.play_count).label('total')
    ).group_by(Song.artist).order_by(db.desc('total')).limit(10).all()
    
    # 时段分布（24小时）
    hourly = db.session.query(
        db.func.strftime('%H', PlayRecord.played_at).label('hour'),
        db.func.count(PlayRecord.id).label('count')
    ).group_by('hour').order_by('hour').all()
    
    hourly_data = {int(h): c for h, c in hourly if h is not None}
    hourly_distribution = [
        {'hour': h, 'count': hourly_data.get(h, 0)}
        for h in range(24)
    ]
    
    return jsonify({
        'code': 200,
        'data': {
            'total_plays': total_plays,
            'top_songs': [s.to_dict() for s in top_songs],
            'artist_distribution': [
                {'name': a, 'value': int(v)}
                for a, v in artist_stats
            ],
            'hourly_distribution': hourly_distribution
        }
    })

@api_bp.route('/songs/<int:song_id>/favorite', methods=['POST'])
def toggle_favorite(song_id):
    """切换收藏状态"""
    song = Song.query.get(song_id)
    if not song:
        return jsonify({'code': 404, 'message': '歌曲不存在'}), 404
    
    song.is_favorite = not song.is_favorite
    db.session.commit()
    
    return jsonify({
        'code': 200,
        'message': '已收藏' if song.is_favorite else '已取消收藏',
        'data': {'is_favorite': song.is_favorite}
    })

@api_bp.route('/songs/<int:song_id>/lyrics', methods=['POST'])
def fetch_lyrics(song_id):
    """从 LRCLIB API 获取歌词"""
    song = Song.query.get(song_id)
    if not song:
        return jsonify({'code': 404, 'message': '歌曲不存在'}), 404
    
    # 如果已有歌词，直接返回
    if song.lyrics:
        return jsonify({'code': 200, 'data': {'lyrics': song.lyrics, 'source': 'cache'}})
    
    try:
        # 调用 LRCLIB API 搜索歌词
        query = f"{song.title} {song.artist}"
        resp = requests.get(
            'https://lrclib.net/api/search',
            params={'q': query},
            timeout=10
        )
        resp.raise_for_status()
        data = resp.json()
        
        # LRCLIB 返回的是数组，不是 {results: [...]}
        if not isinstance(data, list) or len(data) == 0:
            return jsonify({'code': 404, 'message': '未找到歌词'}), 404
        
        # 取第一个结果，优先用 syncedLyrics（带时间戳）
        result = data[0]
        lyrics_text = result.get('syncedLyrics') or result.get('plainLyrics', '')
        
        if not lyrics_text.strip():
            return jsonify({'code': 404, 'message': '歌词内容为空'}), 404
        
        # 保存到数据库
        song.lyrics = lyrics_text
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'data': {'lyrics': lyrics_text, 'source': 'lrclib'}
        })
        
    except requests.RequestException as e:
        return jsonify({'code': 500, 'message': f'获取歌词失败: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'code': 500, 'message': f'处理出错: {str(e)}'}), 500


# ==================== 歌单相关 API ====================

@api_bp.route('/playlists', methods=['GET'])
def get_playlists():
    """获取所有歌单"""
    playlists = Playlist.query.order_by(Playlist.created_at.desc()).all()
    return jsonify({
        'code': 200,
        'data': [p.to_dict() for p in playlists]
    })

@api_bp.route('/playlists', methods=['POST'])
def create_playlist():
    """创建歌单"""
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    if not name:
        return jsonify({'code': 400, 'message': '歌单名称不能为空'}), 400
    
    playlist = Playlist(name=name)
    db.session.add(playlist)
    db.session.commit()
    
    return jsonify({
        'code': 200,
        'message': '创建成功',
        'data': playlist.to_dict()
    })

@api_bp.route('/playlists/<int:playlist_id>', methods=['DELETE'])
def delete_playlist(playlist_id):
    """删除歌单"""
    playlist = Playlist.query.get(playlist_id)
    if not playlist:
        return jsonify({'code': 404, 'message': '歌单不存在'}), 404
    
    # 先删除关联记录
    PlaylistSong.query.filter_by(playlist_id=playlist_id).delete()
    db.session.delete(playlist)
    db.session.commit()
    
    return jsonify({'code': 200, 'message': '删除成功'})

@api_bp.route('/playlists/<int:playlist_id>/songs', methods=['GET'])
def get_playlist_songs(playlist_id):
    """获取歌单内的歌曲"""
    playlist = Playlist.query.get(playlist_id)
    if not playlist:
        return jsonify({'code': 404, 'message': '歌单不存在'}), 404
    
    # 通过关联表查询歌曲
    playlist_songs = PlaylistSong.query.filter_by(playlist_id=playlist_id).all()
    song_ids = [ps.song_id for ps in playlist_songs]
    songs = Song.query.filter(Song.id.in_(song_ids)).all()
    
    return jsonify({
        'code': 200,
        'data': [s.to_dict() for s in songs]
    })

@api_bp.route('/playlists/<int:playlist_id>/songs', methods=['POST'])
def add_song_to_playlist(playlist_id):
    """添加歌曲到歌单"""
    playlist = Playlist.query.get(playlist_id)
    if not playlist:
        return jsonify({'code': 404, 'message': '歌单不存在'}), 404
    
    data = request.get_json() or {}
    song_id = data.get('song_id')
    if not song_id:
        return jsonify({'code': 400, 'message': '缺少歌曲ID'}), 400
    
    song = Song.query.get(song_id)
    if not song:
        return jsonify({'code': 404, 'message': '歌曲不存在'}), 404
    
    # 检查是否已存在
    exists = PlaylistSong.query.filter_by(playlist_id=playlist_id, song_id=song_id).first()
    if exists:
        return jsonify({'code': 400, 'message': '歌曲已在歌单中'}), 400
    
    ps = PlaylistSong(playlist_id=playlist_id, song_id=song_id)
    db.session.add(ps)
    db.session.commit()
    
    return jsonify({'code': 200, 'message': '添加成功'})

@api_bp.route('/playlists/<int:playlist_id>/songs/<int:song_id>', methods=['DELETE'])
def remove_song_from_playlist(playlist_id, song_id):
    """从歌单移除歌曲"""
    ps = PlaylistSong.query.filter_by(playlist_id=playlist_id, song_id=song_id).first()
    if not ps:
        return jsonify({'code': 404, 'message': '歌曲不在歌单中'}), 404
    
    db.session.delete(ps)
    db.session.commit()
    
    return jsonify({'code': 200, 'message': '移除成功'})
