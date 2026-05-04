# 接口文档 (REST API)

**Base URL**: `http://localhost:5000/api`

**跨域支持**: Flask-CORS 已配置，前端可直调。

---

## 1. 获取歌曲列表

```
GET /api/songs
```

**请求参数 (Query)**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| keyword | string | 否 | 搜索关键词（匹配歌名/歌手）|

**响应示例**:

```json
{
  "code": 200,
  "data": [
    {
      "id": 1,
      "title": "晴天",
      "artist": "周杰伦",
      "album": "叶惠美",
      "duration": 269,
      "duration_str": "04:29",
      "cover_url": "/api/songs/1/cover",
      "created_at": "2026-05-04 12:00:00"
    }
  ],
  "total": 1
}
```

---

## 2. 上传歌曲

```
POST /api/songs
```

**请求类型**: `multipart/form-data`

**请求参数 (Body)**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| file | File | 是 | MP3 音频文件 |

**响应示例**:

```json
{
  "code": 200,
  "message": "上传成功",
  "data": {
    "id": 1,
    "title": "晴天",
    "artist": "周杰伦",
    "duration": 269
  }
}
```

**错误响应**:

```json
{
  "code": 400,
  "message": "仅支持 MP3 格式"
}
```

---

## 3. 获取歌曲详情

```
GET /api/songs/:id
```

**路径参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| id | integer | 歌曲 ID |

**响应示例**:

```json
{
  "code": 200,
  "data": {
    "id": 1,
    "title": "晴天",
    "artist": "周杰伦",
    "album": "叶惠美",
    "duration": 269,
    "duration_str": "04:29",
    "cover_url": "/api/songs/1/cover",
    "play_url": "/api/songs/1/play"
  }
}
```

---

## 4. 播放音频（文件流）

```
GET /api/songs/:id/play
```

**说明**: 直接返回 MP3 文件流，供 `<audio>` 标签播放。

---

## 5. 获取封面图片

```
GET /api/songs/:id/cover
```

**说明**: 返回封面图片（JPEG/PNG）。如无封面，返回默认占位图。

---

## 6. 删除歌曲

```
DELETE /api/songs/:id
```

**响应示例**:

```json
{
  "code": 200,
  "message": "删除成功"
}
```

---

## 通用响应格式

```json
{
  "code": 200,        // HTTP 状态码
  "message": "提示信息",
  "data": {}          // 业务数据
}
```

## HTTP 状态码

| 状态码 | 含义 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |
