# MusicPlayer 后端代码讲解文档

## 一、项目架构概述

本项目采用 **Flask + SQLAlchemy + SQLite** 的后端架构，遵循 **MVC 分层设计** 思想：

| 层级 | 文件 | 职责 |
|------|------|------|
| **入口层** | `app.py` | Flask 应用初始化、注册扩展、创建数据库 |
| **配置层** | `config.py` | 集中管理所有配置项（路径、上传限制等） |
| **模型层** | `models.py` | 数据库表结构设计（ORM 映射） |
| **路由层** | `routes.py` | RESTful API 接口实现 |
| **工具层** | `utils.py` | MP3 元数据解析、封面提取等通用功能 |

```
请求 → routes.py（路由分发） → models.py（数据操作） → SQLite
                ↓
            utils.py（元数据解析/文件处理）
```

---

## 二、app.py - 应用入口与初始化

### 2.1 设计模式：应用工厂模式

```python
def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # 初始化扩展
    db.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # 注册蓝图
    app.register_blueprint(api_bp)
    
    # 自动创建上传目录和数据库表
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['COVER_FOLDER'], exist_ok=True)
    
    with app.app_context():
        db.create_all()
    
    return app
```

### 2.2 关键技术点

| 技术点 | 说明 |
|--------|------|
| **应用工厂** | 使用 `create_app()` 函数而非全局实例，便于测试和扩展 |
| **蓝图注册** | `api_bp` 将所有 `/api/*` 路由集中管理，模块化清晰 |
| **CORS 跨域** | `Flask-CORS` 允许前端 `localhost:5173` 访问后端接口 |
| **自动建表** | `db.create_all()` 在启动时自动检测并创建缺失的数据表 |
| **目录创建** | `exist_ok=True` 确保上传目录存在，避免首次运行报错 |

---

## 三、config.py - 配置集中管理

### 3.1 代码结构

```python
class Config:
    SECRET_KEY = 'dev-secret-key'
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(BASE_DIR, "music.db")}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    COVER_FOLDER = os.path.join(UPLOAD_FOLDER, 'covers')
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB
    
    ALLOWED_EXTENSIONS = {'mp3'}
```

### 3.2 设计意图

- **配置类化**：所有配置集中在一个类中，便于后续扩展（如开发/测试/生产环境切换）
- **路径自动推导**：使用 `os.path.abspath(__file__)` 确保路径在不同操作系统上都能正确解析
- **安全限制**：`MAX_CONTENT_LENGTH` 防止恶意上传超大文件导致服务器崩溃

---

## 四、models.py - 数据库模型设计（ORM）

### 4.1 核心思想

使用 **SQLAlchemy ORM** 将 Python 类映射到数据库表，避免手写 SQL，同时利用面向对象的方式操作数据。

### 4.2 歌曲表（songs）

```python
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
```

**字段设计说明**：

| 字段 | 类型 | 设计理由 |
|------|------|---------|
| `id` | INTEGER PK | 自增主键，唯一标识每首歌曲 |
| `title` | VARCHAR(200) | 歌名，非空约束确保数据完整性 |
| `artist/album` | VARCHAR(200) | 歌手和专辑，设置默认值防止空值显示 |
| `duration` | INTEGER | 时长（秒），整数存储便于计算和格式化 |
| `filename` | VARCHAR(300) UNIQUE | 存储文件名（UUID 生成），唯一约束防止重复文件 |
| `cover_filename` | VARCHAR(300) | 封面图片文件名，可为空（无封面时用默认图） |
| `lyrics` | Text | 歌词内容较长，使用 Text 类型 |
| `is_favorite` | Boolean | 收藏状态，默认 False |
| `play_count` | Integer | 播放次数统计，默认 0 |

### 4.3 播放记录表（play_records）

```python
class PlayRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    song_id = db.Column(db.Integer, db.ForeignKey('songs.id'), nullable=False)
    played_at = db.Column(db.DateTime, default=datetime.now)
```

**设计意图**：
- 单独记录每次播放的时间点，支持后续做**时段分布统计**
- 使用外键 `db.ForeignKey('songs.id')` 保证数据引用完整性

### 4.4 歌单表（playlists）与关联表（playlist_songs）

```python
class Playlist(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)

class PlaylistSong(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    playlist_id = db.Column(db.Integer, db.ForeignKey('playlists.id'), nullable=False)
    song_id = db.Column(db.Integer, db.ForeignKey('songs.id'), nullable=False)
    
    __table_args__ = (db.UniqueConstraint('playlist_id', 'song_id', name='uix_playlist_song'),)
```

**多对多关系设计**：

```
┌─────────────┐     ┌─────────────────┐     ┌─────────────┐
│  playlists  │◄────┤ playlist_songs  ├────►│    songs    │
│  (歌单)      │  1:N│   (关联表)       │ N:1 │  (歌曲)      │
└─────────────┘     └─────────────────┘     └─────────────┘
```

- **关联表** `playlist_songs` 实现**多对多关系**：一首歌曲可以在多个歌单，一个歌单可以有多首歌曲
- **联合唯一约束** `uix_playlist_song` 防止同一首歌被重复添加到同一个歌单

### 4.5 to_dict() 序列化方法

```python
def to_dict(self):
    minutes = self.duration // 60
    seconds = self.duration % 60
    return {
        'id': self.id,
        'title': self.title,
        # ...
        'duration_str': f'{minutes:02d}:{seconds:02d}',
        'cover_url': f'/api/songs/{self.id}/cover' if self.cover_filename else None,
        'play_url': f'/api/songs/{self.id}/play',
    }
```

**设计亮点**：
- 在模型层完成**数据格式化**（如 `duration_str` 将秒转为 `MM:SS` 格式）
- 直接生成**资源 URL**（封面、播放链接），前端无需拼接路径

---

## 五、routes.py - RESTful API 设计

### 5.1 路由组织方式

使用 **Flask Blueprint** 将所有 API 路由集中管理：

```python
api_bp = Blueprint('api', __name__, url_prefix='/api')
```

**优势**：
- 所有接口统一前缀 `/api`，便于维护和版本控制
- 蓝图可独立注册、卸载，模块化程度高

### 5.2 歌曲管理接口

#### 5.2.1 列表查询（GET /api/songs）

```python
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
    return jsonify({'code': 200, 'data': [s.to_dict() for s in songs]})
```

**技术要点**：
- **条件查询**：通过 `request.args` 获取 URL 参数，实现关键词搜索
- **模糊匹配**：`Song.title.contains(keyword)` 使用 SQL `LIKE` 语法
- **链式调用**：`query.filter().order_by().all()` 体现 SQLAlchemy 的链式查询风格
- **ORM 转 JSON**：列表推导式 `[s.to_dict() for s in songs]` 批量序列化

#### 5.2.2 文件上传（POST /api/songs）

```python
@api_bp.route('/songs', methods=['POST'])
def upload_song():
    file = request.files['file']
    
    # 文件验证
    if not allowed_file(file.filename):
        return jsonify({'code': 400, 'message': '仅支持 MP3 格式'}), 400
    
    # 保存文件
    filename = generate_filename(file.filename)
    filepath = os.path.join(upload_folder, filename)
    file.save(filepath)
    
    # 解析元数据
    meta = parse_metadata(filepath)
    
    # 优先级：用户填写 > ID3标签 > 文件名
    title = request.form.get('title', '').strip() or meta['title'] or os.path.splitext(file.filename)[0]
    
    # 保存封面
    cover_filename = save_cover(meta['cover_data'], cover_folder)
    
    song = Song(title=title, artist=meta['artist'], ...)
    db.session.add(song)
    db.session.commit()
```

**技术要点**：
- **文件接收**：`request.files['file']` 获取 multipart/form-data 上传的文件
- **类型校验**：`allowed_file()` 通过扩展名白名单限制上传格式
- **防重名**：`generate_filename()` 使用 UUID 生成唯一文件名，避免覆盖
- **元数据解析**：调用 `mutagen` 库读取 MP3 的 ID3 标签（歌名、歌手、专辑、时长、封面）
- **优先级策略**：用户手动填写 > 自动解析 > 文件名回退，确保信息完整性
- **事务提交**：`db.session.add()` + `db.session.commit()` 保证数据一致性

#### 5.2.3 音频流播放（GET /api/songs/:id/play）

```python
@api_bp.route('/songs/<int:song_id>/play', methods=['GET'])
def play_song(song_id):
    song = Song.query.get(song_id)
    if not song:
        return jsonify({'code': 404, 'message': '歌曲不存在'}), 404
    
    upload_folder = current_app.config['UPLOAD_FOLDER']
    return send_from_directory(upload_folder, song.filename)
```

**技术要点**：
- **路径参数**：`<int:song_id>` 自动将 URL 片段转为整数类型
- **文件流返回**：`send_from_directory()` 直接返回文件流，支持 `<audio>` 标签播放
- **动态路径**：使用 `current_app.config` 读取配置中的上传目录，避免硬编码

### 5.3 歌单接口设计

#### 5.3.1 添加歌曲到歌单

```python
@api_bp.route('/playlists/<int:playlist_id>/songs', methods=['POST'])
def add_song_to_playlist(playlist_id):
    data = request.get_json() or {}
    song_id = data.get('song_id')
    
    # 检查是否已存在
    exists = PlaylistSong.query.filter_by(playlist_id=playlist_id, song_id=song_id).first()
    if exists:
        return jsonify({'code': 400, 'message': '歌曲已在歌单中'}), 400
    
    ps = PlaylistSong(playlist_id=playlist_id, song_id=song_id)
    db.session.add(ps)
    db.session.commit()
```

**技术要点**：
- **防重复**：先查询再插入，利用数据库唯一约束保证数据 clean
- **JSON 请求体**：`request.get_json()` 解析 JSON 格式的 POST 数据

### 5.4 统计接口设计

```python
@api_bp.route('/stats', methods=['GET'])
def get_stats():
    # 总播放次数
    total_plays = db.session.query(db.func.count(PlayRecord.id)).scalar() or 0
    
    # 歌手分布 - GROUP BY 聚合查询
    artist_stats = db.session.query(
        Song.artist,
        db.func.sum(Song.play_count).label('total')
    ).group_by(Song.artist).order_by(db.desc('total')).limit(10).all()
    
    # 时段分布 - 按小时分组
    hourly = db.session.query(
        db.func.strftime('%H', PlayRecord.played_at).label('hour'),
        db.func.count(PlayRecord.id).label('count')
    ).group_by('hour').order_by('hour').all()
```

**技术要点**：
- **聚合函数**：`db.func.count()`、`db.func.sum()` 对应 SQL 的 COUNT、SUM
- **GROUP BY**：`group_by(Song.artist)` 实现按歌手分组统计
- **SQLite 时间函数**：`strftime('%H', ...)` 提取小时数，用于时段分布
- **标量查询**：`.scalar()` 直接返回单个数值，而非结果集

---

## 六、utils.py - 工具函数

### 6.1 MP3 元数据解析

```python
def parse_metadata(filepath):
    result = {
        'title': None,
        'artist': '未知歌手',
        'album': '未知专辑',
        'duration': 0,
        'cover_data': None
    }
    
    try:
        audio = MP3(filepath)
        result['duration'] = int(audio.info.length)
        
        if audio.tags:
            tags = audio.tags
            result['title'] = _get_tag(tags, 'TIT2')
            result['artist'] = _get_tag(tags, 'TPE1', '未知歌手')
            result['album'] = _get_tag(tags, 'TALB', '未知专辑')
            
            # 提取 APIC 封面数据
            for tag in tags.values():
                if tag.FrameID == 'APIC':
                    result['cover_data'] = tag.data
                    break
    except Exception as e:
        print(f"解析元数据出错: {e}")
    
    return result
```

**技术要点**：
- **mutagen 库**：Python 标准的多媒体元数据解析库，支持 MP3、FLAC、OGG 等格式
- **ID3 标签**：`TIT2`(标题)、`TPE1`(歌手)、`TALB`(专辑) 是 ID3v2.3 标准标签
- **APIC 封面**：遍历所有标签找到 `APIC` 帧，提取二进制图片数据
- **异常处理**：解析失败时返回默认值，不影响主流程

### 6.2 封面保存

```python
def save_cover(cover_data, cover_folder):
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
```

**技术要点**：
- **Pillow 图像处理**：将二进制图片数据转为 Image 对象，统一转为 RGB 模式后保存为 JPEG
- **格式兼容**：`RGBA` 和 `P` 模式（带透明通道）先转为 `RGB`，避免 JPEG 不支持透明度报错
- **质量压缩**：`quality=85` 在画质和文件大小之间取得平衡
- **UUID 命名**：避免封面图片文件名冲突

---

## 七、数据库设计总结

### 7.1 ER 图

```
┌─────────────┐       ┌─────────────────┐       ┌─────────────┐
│    songs    │◄──────┤ playlist_songs  ├──────►│  playlists  │
│   (歌曲)     │  1:N  │   (关联表)       │  N:1  │   (歌单)     │
└──────┬──────┘       └─────────────────┘       └─────────────┘
       │
       │ 1:N
       ▼
┌─────────────┐
│play_records │
│ (播放记录)   │
└─────────────┘
```

### 7.2 设计规范

| 规范 | 说明 |
|------|------|
| **主键** | 全部使用自增整数 `id`，简单高效 |
| **外键** | `playlist_songs` 使用外键约束，保证引用完整性 |
| **默认值** | 所有可选字段设置合理默认值（如 `未知歌手`、`0`、`False`） |
| **唯一约束** | `filename` 唯一防止重复文件；`playlist_id + song_id` 联合唯一防止重复添加 |
| **时间戳** | 所有表均包含 `created_at`，便于排序和追溯 |

---

## 八、关键技术点总结

| 技术 | 应用场景 | 代码位置 |
|------|---------|---------|
| **Flask 应用工厂** | 应用初始化、测试友好 | `app.py` |
| **Blueprint 蓝图** | API 路由模块化 | `routes.py` |
| **SQLAlchemy ORM** | 数据库操作、关系映射 | `models.py` |
| **Flask-CORS** | 前后端跨域通信 | `app.py` |
| **mutagen** | MP3 元数据解析 | `utils.py` |
| **Pillow** | 封面图片处理 | `utils.py` |
| **UUID 重命名** | 防止文件名冲突 | `utils.py` |
| **SQL 聚合查询** | 播放统计 | `routes.py` |
| **多对多关联表** | 歌单-歌曲关系 | `models.py` |

---

## 九、答辩常见问答准备

**Q1：为什么选择 SQLite 而不是 MySQL？**
> 本项目是单机音乐播放器，SQLite 零配置、单文件存储、无需额外安装服务，非常适合课程大作业场景。SQLite 完全支持 SQL 标准、事务、外键和多表关联，功能上完全满足需求。

**Q2：如何防止重复文件上传？**
> 后端使用 UUID 生成唯一文件名存储到磁盘，同时数据库 `filename` 字段设置 `UNIQUE` 约束，双重保障防止冲突。

**Q3：歌曲元数据从哪里来？**
> 使用 `mutagen` 库解析 MP3 文件的 ID3 标签。如果文件本身没有标签，前端弹窗让用户手动填写，后端采用"用户输入 > ID3标签 > 文件名"的三级回退策略。

**Q4：歌单系统为什么用关联表而不是数组字段？**
> 多对多关系必须使用关联表。一首歌曲可以在多个歌单，一个歌单可以有多首歌曲，用数组字段无法满足这种灵活关系，且违反数据库第一范式。
