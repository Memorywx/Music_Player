import axios from 'axios'

const API_BASE = 'http://localhost:5000/api'

const api = axios.create({
  baseURL: API_BASE,
  timeout: 30000
})

export const getSongs = (keyword = '') => {
  return api.get('/songs', { params: { keyword } })
}

export const getSong = (id) => {
  return api.get(`/songs/${id}`)
}

export const uploadSong = (formData) => {
  return api.post('/songs', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

export const deleteSong = (id) => {
  return api.delete(`/songs/${id}`)
}

export const getPlayUrl = (id) => {
  return `${API_BASE}/songs/${id}/play`
}

export const getCoverUrl = (id) => {
  return `${API_BASE}/songs/${id}/cover`
}

export const fetchLyrics = (id) => {
  return api.post(`/songs/${id}/lyrics`)
}

export const toggleFavorite = (id) => {
  return api.post(`/songs/${id}/favorite`)
}

export const recordPlay = (id) => {
  return api.post(`/songs/${id}/play-record`)
}

export const getStats = () => {
  return api.get('/stats')
}

// 歌单相关
export const getPlaylists = () => api.get('/playlists')
export const createPlaylist = (name) => api.post('/playlists', { name })
export const deletePlaylist = (id) => api.delete(`/playlists/${id}`)
export const getPlaylistSongs = (id) => api.get(`/playlists/${id}/songs`)
export const addSongToPlaylist = (playlistId, songId) => api.post(`/playlists/${playlistId}/songs`, { song_id: songId })
export const removeSongFromPlaylist = (playlistId, songId) => api.delete(`/playlists/${playlistId}/songs/${songId}`)
