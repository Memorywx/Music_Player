# 🎵 MusicPlayer - 简易音乐播放网站

基于 Flask + Vue 3 的本地音乐播放器，支持上传 MP3、歌词同步、歌单管理、播放统计等功能。

---

## 📁 项目结构

```
music_player/
├── backend/          # Flask 后端
│   ├── app.py        # 入口文件
│   ├── models.py     # 数据库模型
│   ├── routes.py     # API 接口
│   ├── utils.py      # MP3 元数据解析
│   └── uploads/      # 上传的音乐文件
├── frontend/         # Vue 3 前端
│   ├── src/          # 源代码
│   └── index.html    # 入口页面
└── docs/             # 文档
```

---

## 🚀 启动方式

### 1. 克隆项目

```bash
cd music_player
```

### 2. 启动后端

```bash
cd backend
pip install -r requirements.txt
python app.py
```

后端服务运行在 `http://localhost:5000`

### 3. 启动前端（另开终端）

```bash
cd frontend
npm install
npm run dev
```

前端服务运行在 `http://localhost:5173`

### 4. 打开浏览器

访问 `http://localhost:5173` 即可使用

---

## 🎮 使用说明

| 功能 | 操作 |
|------|------|
| **上传歌曲** | 点击右上角「上传歌曲」，支持多选 MP3 |
| **播放控制** | 空格 = 播放/暂停，← → = 切歌 |
| **歌词显示** | 点击播放器「词」按钮，自动联网获取歌词 |
| **收藏歌曲** | 点击歌曲右侧 ♡/♥ |
| **筛选收藏** | 勾选顶部「只看收藏」 |
| **歌单管理** | 点击「+ 新建」创建歌单，📁 按钮添加歌曲 |
| **播放统计** | 点击「📊 统计」查看播放排行和时段分布 |
| **最近播放** | 右侧自动记录最近 30 首 |

---

## 🛠 技术栈

- **后端**：Python 3 + Flask + SQLAlchemy + SQLite
- **前端**：Vue 3 + Vite + ECharts
- **依赖库**：mutagen（MP3 解析）、Pillow（封面处理）

---

## ⚠️ 注意事项

1. 首次上传的歌曲可能需要手动填写歌名和歌手（如果 MP3 没有 ID3 标签）
2. 歌词从 LRCLIB API 获取，部分冷门歌曲可能没有收录
3. 数据库和上传文件都在 `backend/` 目录下，不要删除 `uploads/` 文件夹
