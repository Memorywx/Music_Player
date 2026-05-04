<template>
  <div class="app">
    <!-- 顶部栏 -->
    <header class="header">
      <div class="logo">
        <div class="logo-icon">🎵</div>
        <div class="logo-text">MusicPlayer</div>
      </div>
      <div class="search-box">
        <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="11" cy="11" r="8"/>
          <path d="m21 21-4.35-4.35"/>
        </svg>
        <input 
          v-model="keyword" 
          @input="handleSearch"
          placeholder="搜索歌名 / 歌手..." 
        />
      </div>
      <label class="filter-fav">
        <input type="checkbox" v-model="onlyFavorite" @change="handleSearch" />
        <span class="fav-check">
          <span v-if="onlyFavorite">♥</span>
          <span v-else>♡</span>
          只看收藏
        </span>
      </label>
      <button class="stats-toggle" :class="{ active: showStats }" @click="toggleStats">
        📊 统计
      </button>
      <Upload @upload-success="loadSongs" />
    </header>

    <!-- 主内容区 -->
    <!-- 新建歌单弹窗 -->
    <Teleport to="body">
      <div v-if="showNewPlaylistDialog" class="dialog-overlay" @click.self="showNewPlaylistDialog = false">
        <div class="dialog">
          <h3>新建歌单</h3>
          <input v-model="newPlaylistName" placeholder="歌单名称" @keydown.enter="createNewPlaylist" />
          <div class="dialog-actions">
            <button class="btn-cancel" @click="showNewPlaylistDialog = false">取消</button>
            <button class="btn-confirm" @click="createNewPlaylist">创建</button>
          </div>
        </div>
      </div>
    </Teleport>

    <main class="main">
      <div class="content-area">
        <template v-if="!showStats">
          <div class="section-title">
            <span>🎼 {{ currentPlaylistId === null ? '歌曲列表' : playlists.find(p => p.id === currentPlaylistId)?.name }}</span>
            <span class="count">{{ filteredSongs.length }} 首</span>
          </div>
          
          <!-- 歌单标签栏 -->
          <div class="playlist-tabs">
            <button 
              class="playlist-tab" 
              :class="{ active: currentPlaylistId === null }"
              @click="selectPlaylist(null)"
            >
              全部
            </button>
            <button 
              v-for="pl in playlists" 
              :key="pl.id"
              class="playlist-tab"
              :class="{ active: currentPlaylistId === pl.id }"
              @click="selectPlaylist(pl.id)"
            >
              {{ pl.name }}
              <span class="tab-delete" @click.stop="deletePlaylistById(pl.id)">✕</span>
            </button>
            <button class="playlist-tab new" @click="showNewPlaylistDialog = true">
              + 新建
            </button>
          </div>
          
          <SongList 
            :songs="filteredSongs" 
            :currentId="currentSong?.id"
            :playlists="playlists"
            @play="playSong"
            @delete="deleteSong"
            @toggle-favorite="toggleFavorite"
            @add-to-playlist="addSongToPlaylistHandler"
          />
        </template>
        <template v-else>
          <StatsPanel :visible="showStats" :stats="statsData" />
        </template>
      </div>
      <HistoryPanel
        :visible="!showStats"
        :historyIds="historyIds"
        :songs="songs"
        :currentId="currentSong?.id"
        @play="playSong"
        @clear="clearHistory"
      />
    </main>

    <!-- 底部播放器 -->
    <Player 
      ref="playerRef"
      :song="currentSong" 
      :songs="songs"
      @play-next="playNext"
      @play-prev="playPrev"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { getSongs, deleteSong as apiDeleteSong, toggleFavorite as apiToggleFavorite, recordPlay, getStats, getPlaylists, createPlaylist, deletePlaylist, getPlaylistSongs, addSongToPlaylist } from './api'
import SongList from './components/SongList.vue'
import Player from './components/Player.vue'
import Upload from './components/Upload.vue'
import HistoryPanel from './components/HistoryPanel.vue'
import StatsPanel from './components/StatsPanel.vue'

const songs = ref([])
const currentSong = ref(null)
const keyword = ref('')
const onlyFavorite = ref(false)
const historyIds = ref([])
const playerRef = ref(null)
const showStats = ref(false)
const statsData = ref(null)

// 歌单状态
const playlists = ref([])
const currentPlaylistId = ref(null)
const playlistSongs = ref([])
const showNewPlaylistDialog = ref(false)
const newPlaylistName = ref('')

const LS_HISTORY = 'music_player_history'

const loadHistory = () => {
  try {
    historyIds.value = JSON.parse(localStorage.getItem(LS_HISTORY) || '[]')
  } catch {
    historyIds.value = []
  }
}

const addToHistory = (song) => {
  if (!song) return
  let list = [...historyIds.value]
  list = list.filter(id => id !== song.id)
  list.unshift(song.id)
  if (list.length > 30) list = list.slice(0, 30)
  historyIds.value = list
  localStorage.setItem(LS_HISTORY, JSON.stringify(list))
}

const clearHistory = () => {
  historyIds.value = []
  localStorage.removeItem(LS_HISTORY)
}

const loadSongs = async () => {
  try {
    const res = await getSongs(keyword.value)
    songs.value = res.data.data || []
    
    const savedSongId = localStorage.getItem('music_player_song_id')
    if (savedSongId) {
      const savedSong = songs.value.find(s => String(s.id) === savedSongId)
      if (savedSong) {
        currentSong.value = savedSong
        return
      }
    }
    
    if (songs.value.length > 0 && !currentSong.value) {
      currentSong.value = songs.value[0]
    }
  } catch (e) {
    console.error('加载歌曲失败', e)
  }
}

const filteredSongs = computed(() => {
  let list = currentPlaylistId.value !== null ? playlistSongs.value : songs.value
  if (onlyFavorite.value) {
    list = list.filter(s => s.is_favorite)
  }
  return list
})

const handleSearch = () => {
  loadSongs()
}

const playSong = async (song) => {
  currentSong.value = song
  addToHistory(song)
  try {
    await recordPlay(song.id)
    const s = songs.value.find(item => item.id === song.id)
    if (s) s.play_count = (s.play_count || 0) + 1
  } catch (e) {
    console.error('记录播放失败', e)
  }
}

const playNext = () => {
  if (!songs.value.length) return
  const idx = songs.value.findIndex(s => s.id === currentSong.value?.id)
  const nextIdx = (idx + 1) % songs.value.length
  currentSong.value = songs.value[nextIdx]
  addToHistory(currentSong.value)
}

const playPrev = () => {
  if (!songs.value.length) return
  const idx = songs.value.findIndex(s => s.id === currentSong.value?.id)
  const prevIdx = (idx - 1 + songs.value.length) % songs.value.length
  currentSong.value = songs.value[prevIdx]
  addToHistory(currentSong.value)
}

const deleteSong = async (id) => {
  if (!confirm('确定删除这首歌曲？')) return
  try {
    await apiDeleteSong(id)
    if (currentSong.value?.id === id) {
      currentSong.value = songs.value.find(s => s.id !== id) || null
    }
    loadSongs()
  } catch (e) {
    alert('删除失败')
  }
}

const toggleFavorite = async (id) => {
  try {
    await apiToggleFavorite(id)
    const song = songs.value.find(s => s.id === id)
    if (song) {
      song.is_favorite = !song.is_favorite
    }
  } catch (e) {
    alert('操作失败')
  }
}

const loadStats = async () => {
  try {
    const res = await getStats()
    statsData.value = res.data.data
  } catch (e) {
    console.error('加载统计失败', e)
  }
}

const toggleStats = () => {
  showStats.value = !showStats.value
  if (showStats.value) {
    loadStats()
  }
}

// 歌单方法
const loadPlaylists = async () => {
  try {
    const res = await getPlaylists()
    playlists.value = res.data.data || []
  } catch (e) {
    console.error('加载歌单失败', e)
  }
}

const selectPlaylist = async (id) => {
  currentPlaylistId.value = id
  if (id !== null) {
    try {
      const res = await getPlaylistSongs(id)
      playlistSongs.value = res.data.data || []
    } catch (e) {
      console.error('加载歌单歌曲失败', e)
    }
  }
}

const createNewPlaylist = async () => {
  const name = newPlaylistName.value.trim()
  if (!name) return
  try {
    await createPlaylist(name)
    newPlaylistName.value = ''
    showNewPlaylistDialog.value = false
    loadPlaylists()
  } catch (e) {
    alert('创建失败')
  }
}

const deletePlaylistById = async (id) => {
  if (!confirm('确定删除这个歌单？歌单内的歌曲不会被删除')) return
  try {
    await deletePlaylist(id)
    if (currentPlaylistId.value === id) {
      currentPlaylistId.value = null
    }
    loadPlaylists()
  } catch (e) {
    alert('删除失败')
  }
}

const addSongToPlaylistHandler = async (songId, playlistId) => {
  try {
    await addSongToPlaylist(playlistId, songId)
    alert('添加成功')
    // 如果在当前歌单视图，刷新列表
    if (currentPlaylistId.value === playlistId) {
      selectPlaylist(playlistId)
    }
  } catch (e) {
    alert(e.response?.data?.message || '添加失败')
  }
}

const handleKeydown = (e) => {
  if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return
  
  switch (e.code) {
    case 'Space':
      e.preventDefault()
      playerRef.value?.togglePlay()
      break
    case 'ArrowLeft':
      e.preventDefault()
      playPrev()
      break
    case 'ArrowRight':
      e.preventDefault()
      playNext()
      break
  }
}

onMounted(() => {
  loadSongs()
  loadHistory()
  loadPlaylists()
  window.addEventListener('keydown', handleKeydown)
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', handleKeydown)
})
</script>

<style scoped>
.app {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: linear-gradient(135deg, #0c1020 0%, #161b2e 50%, #0f1423 100%);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}

.header {
  display: flex;
  align-items: center;
  padding: 14px 24px;
  gap: 16px;
  background: rgba(255,255,255,0.03);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(255,255,255,0.06);
  flex-shrink: 0;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-right: 8px;
}

.logo-icon {
  width: 36px;
  height: 36px;
  background: linear-gradient(135deg, #e94560, #ff6b6b);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  box-shadow: 0 4px 15px rgba(233, 69, 96, 0.3);
}

.logo-text {
  font-size: 18px;
  font-weight: 700;
  background: linear-gradient(135deg, #fff, #a0a8c0);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  letter-spacing: -0.5px;
}

.search-box {
  flex: 1;
  max-width: 380px;
  position: relative;
}

.search-box .search-icon {
  position: absolute;
  left: 12px;
  top: 50%;
  transform: translateY(-50%);
  width: 16px;
  height: 16px;
  color: rgba(255,255,255,0.4);
  pointer-events: none;
}

.search-box input {
  width: 100%;
  padding: 10px 14px 10px 38px;
  border-radius: 24px;
  border: 1px solid rgba(255,255,255,0.08);
  background: rgba(255,255,255,0.05);
  color: #fff;
  outline: none;
  font-size: 13px;
  transition: all 0.3s;
}

.search-box input:focus {
  border-color: rgba(233, 69, 96, 0.5);
  background: rgba(255,255,255,0.08);
  box-shadow: 0 0 0 3px rgba(233, 69, 96, 0.1);
}

.search-box input::placeholder {
  color: rgba(255,255,255,0.35);
}

.filter-fav {
  display: flex;
  align-items: center;
  cursor: pointer;
  user-select: none;
  white-space: nowrap;
}

.filter-fav input {
  display: none;
}

.fav-check {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border-radius: 20px;
  border: 1px solid rgba(255,255,255,0.1);
  background: rgba(255,255,255,0.04);
  color: rgba(255,255,255,0.6);
  font-size: 13px;
  transition: all 0.3s;
}

.filter-fav input:checked + .fav-check {
  border-color: rgba(233, 69, 96, 0.5);
  background: rgba(233, 69, 96, 0.15);
  color: #e94560;
}

.fav-check:hover {
  background: rgba(255,255,255,0.08);
}

.stats-toggle {
  padding: 8px 16px;
  border-radius: 20px;
  border: 1px solid rgba(255,255,255,0.1);
  background: rgba(255,255,255,0.04);
  color: rgba(255,255,255,0.6);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.3s;
  white-space: nowrap;
}

.stats-toggle:hover {
  background: rgba(255,255,255,0.08);
}

.stats-toggle.active {
  border-color: rgba(233, 69, 96, 0.5);
  background: rgba(233, 69, 96, 0.15);
  color: #e94560;
}

.main {
  flex: 1;
  display: flex;
  overflow: hidden;
  padding: 20px 0 0 24px;
  gap: 4px;
}

.content-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-width: 0;
}

.section-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 8px 14px 4px;
  font-size: 15px;
  color: rgba(255,255,255,0.9);
  font-weight: 600;
}

.section-title .count {
  font-size: 12px;
  color: rgba(255,255,255,0.4);
  font-weight: 400;
}

/* 歌单标签栏 */
.playlist-tabs {
  display: flex;
  gap: 8px;
  padding: 0 4px 14px 4px;
  overflow-x: auto;
  flex-shrink: 0;
}

.playlist-tabs::-webkit-scrollbar {
  height: 3px;
}

.playlist-tabs::-webkit-scrollbar-thumb {
  background: rgba(255,255,255,0.1);
  border-radius: 2px;
}

.playlist-tab {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 7px 14px;
  border-radius: 20px;
  border: 1px solid rgba(255,255,255,0.1);
  background: rgba(255,255,255,0.04);
  color: rgba(255,255,255,0.6);
  font-size: 13px;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.25s;
  flex-shrink: 0;
}

.playlist-tab:hover {
  background: rgba(255,255,255,0.08);
  border-color: rgba(255,255,255,0.2);
}

.playlist-tab.active {
  background: linear-gradient(135deg, rgba(233, 69, 96, 0.2), rgba(233, 69, 96, 0.1));
  border-color: rgba(233, 69, 96, 0.4);
  color: #e94560;
  font-weight: 600;
}

.playlist-tab.new {
  border-style: dashed;
  color: rgba(255,255,255,0.4);
}

.playlist-tab.new:hover {
  border-color: rgba(233, 69, 96, 0.4);
  color: #e94560;
}

.tab-delete {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  font-size: 10px;
  color: rgba(255,255,255,0.3);
  transition: all 0.2s;
}

.tab-delete:hover {
  background: rgba(255, 68, 68, 0.2);
  color: #ff6b6b;
}

/* 弹窗通用样式 */
.dialog-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.8);
  z-index: 99999;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: 60px 20px;
  overflow-y: auto;
}

.dialog {
  position: relative;
  z-index: 1;
  margin: auto;
  background: linear-gradient(145deg, #1a1e38, #222745);
  padding: 28px;
  border-radius: 18px;
  width: 360px;
  max-width: 90vw;
  box-shadow: 0 25px 80px rgba(0,0,0,0.7), 0 0 0 1px rgba(255,255,255,0.12);
  border: 1px solid rgba(255,255,255,0.15);
}

.dialog h3 {
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
}

.dialog input {
  width: 100%;
  padding: 11px 14px;
  border-radius: 10px;
  border: 1px solid rgba(255,255,255,0.1);
  background: rgba(0,0,0,0.2);
  color: #fff;
  outline: none;
  font-size: 14px;
  margin-bottom: 20px;
}

.dialog input:focus {
  border-color: rgba(233, 69, 96, 0.5);
  box-shadow: 0 0 0 3px rgba(233, 69, 96, 0.1);
}

.dialog-actions {
  display: flex;
  gap: 10px;
}

.dialog-actions button {
  flex: 1;
  padding: 10px;
  border-radius: 10px;
  border: none;
  cursor: pointer;
  font-size: 13px;
  font-weight: 600;
  transition: all 0.2s;
}

.dialog-actions .btn-cancel {
  background: rgba(255,255,255,0.06);
  color: rgba(255,255,255,0.6);
  border: 1px solid rgba(255,255,255,0.1);
}

.dialog-actions .btn-confirm {
  background: linear-gradient(135deg, #e94560, #ff6b6b);
  color: #fff;
}
</style>
