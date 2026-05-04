# 简易音乐播放网站 - 系统设计文档

## 1. 项目概述

一款基于 B/S 架构的本地音乐播放器，支持用户上传 MP3 文件，自动解析歌曲元数据（歌名、歌手、专辑、封面、时长），并提供网页端音乐播放控制。

## 2. 技术架构

```
┌─────────────────────────────────────────┐
│              前端 (Frontend)              │
│     Vue 3 + Vite + Axios + HTML5 Audio   │
└─────────────────────┬───────────────────┘
                      │ HTTP / REST API
                      ▼
┌─────────────────────────────────────────┐
│              后端 (Backend)               │
│        Flask + SQLAlchemy + SQLite        │
│        + Mutagen (MP3 元数据解析)          │
└─────────────────────────────────────────┘
```

## 3. 功能模块

| 模块 | 功能描述 |
|------|----------|
| 歌曲上传 | 支持拖拽/选择 MP3 文件上传，自动解析 ID3 标签 |
| 歌曲管理 | 列表展示、搜索过滤、删除歌曲 |
| 音乐播放 | 播放/暂停、上一首/下一首、进度拖动、音量调节 |
| 播放模式 | 顺序播放、随机播放、单曲循环 |
| 歌曲信息 | 展示歌名、歌手、专辑、封面、时长、当前进度 |

## 4. 项目目录结构

```
music_player/
├── docs/                      # 文档
│   ├── design.md
│   ├── database.md
│   └── api.md
├── backend/                   # Flask 后端
│   ├── app.py                 # 应用入口
│   ├── config.py              # 配置
│   ├── models.py              # 数据模型
│   ├── routes.py              # API 路由
│   ├── utils.py               # 工具函数（元数据解析）
│   ├── requirements.txt
│   └── uploads/               # 上传文件存储
└── frontend/                  # Vue 3 前端
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── main.js            # 入口
        ├── App.vue            # 根组件
        ├── api/               # 后端接口封装
        │   └── index.js
        └── components/        # 组件
            ├── Player.vue     # 播放器组件
            ├── SongList.vue   # 歌曲列表
            ├── Upload.vue     # 上传组件
            └── SongCover.vue  # 封面组件
```

## 5. 运行方式

### 后端启动
```bash
cd backend
pip install -r requirements.txt
python app.py
```

### 前端启动
```bash
cd frontend
npm install
npm run dev
```

## 6. 端口说明

- 前端开发服务器：`http://localhost:5173`
- 后端 API 服务：`http://localhost:5000`
