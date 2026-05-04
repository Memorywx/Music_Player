# 数据库设计文档

## 数据库选型

- **类型**: SQLite（轻量，零配置，适合单机项目）
- **ORM**: SQLAlchemy
- **文件位置**: `backend/music.db`

---

## 数据表结构

### 1. songs 表（歌曲表）

存储上传的歌曲元数据信息。

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PK, AUTO_INCREMENT | 主键 |
| title | VARCHAR(200) | NOT NULL | 歌曲名称 |
| artist | VARCHAR(200) | DEFAULT '未知歌手' | 歌手 |
| album | VARCHAR(200) | DEFAULT '未知专辑' | 专辑 |
| duration | INTEGER | DEFAULT 0 | 时长（秒）|
| filename | VARCHAR(300) | NOT NULL, UNIQUE | 存储文件名（磁盘上）|
| cover_filename | VARCHAR(300) | NULL | 封面图片文件名 |
| created_at | DATETIME | DEFAULT now | 上传时间 |

**索引**: 
- `idx_title` ON title（搜索用）
- `idx_artist` ON artist

---

## ER 图

```
┌─────────────────────────────┐
│           songs             │
├─────────────────────────────┤
│ PK  id           INTEGER    │
│     title        VARCHAR    │
│     artist       VARCHAR    │
│     album        VARCHAR    │
│     duration     INTEGER    │
│     filename     VARCHAR    │
│     cover_filename VARCHAR  │
│     created_at   DATETIME   │
└─────────────────────────────┘
```

> 注：简易版暂不设计用户系统、歌单系统，单表即可满足需求。

---

## SQL 建表语句

```sql
CREATE TABLE songs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(200) NOT NULL,
    artist VARCHAR(200) DEFAULT '未知歌手',
    album VARCHAR(200) DEFAULT '未知专辑',
    duration INTEGER DEFAULT 0,
    filename VARCHAR(300) NOT NULL UNIQUE,
    cover_filename VARCHAR(300),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_title ON songs(title);
CREATE INDEX idx_artist ON songs(artist);
```
