import os
import uuid
from mutagen.mp3 import MP3
from mutagen.id3 import ID3
from mutagen.flac import FLAC
from PIL import Image
import io

ALLOWED_EXTENSIONS = {'mp3'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def generate_filename(original_filename):
    ext = original_filename.rsplit('.', 1)[1].lower()
    return f"{uuid.uuid4().hex}.{ext}"

def parse_metadata(filepath):
    """解析音频文件元数据，返回字典"""
    result = {
        'title': None,
        'artist': '未知歌手',
        'album': '未知专辑',
        'duration': 0,
        'cover_data': None
    }
    
    try:
        if filepath.lower().endswith('.mp3'):
            audio = MP3(filepath)
            result['duration'] = int(audio.info.length)
            
            if audio.tags:
                tags = audio.tags
                result['title'] = _get_tag(tags, 'TIT2')
                result['artist'] = _get_tag(tags, 'TPE1', '未知歌手')
                result['album'] = _get_tag(tags, 'TALB', '未知专辑')
                
                # 提取封面
                for tag in tags.values():
                    if tag.FrameID == 'APIC':
                        result['cover_data'] = tag.data
                        break
    except Exception as e:
        print(f"解析元数据出错: {e}")
    
    return result

def _get_tag(tags, frame_id, default=None):
    if frame_id in tags:
        return str(tags[frame_id])
    return default

def save_cover(cover_data, cover_folder):
    """保存封面图片，返回文件名"""
    if not cover_data:
        return None
    try:
        filename = f"{uuid.uuid4().hex}.jpg"
        filepath = os.path.join(cover_folder, filename)
        
        img = Image.open(io.BytesIO(cover_data))
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
        img.save(filepath, 'JPEG', quality=85)
        return filename
    except Exception as e:
        print(f"保存封面出错: {e}")
        return None

def format_duration(seconds):
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes:02d}:{secs:02d}"
