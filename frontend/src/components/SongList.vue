<template>
  <div class="song-list">
    <div class="list-header">
      <span class="col-index"></span>
      <span class="col-info">歌曲</span>
      <span class="col-album">专辑</span>
      <span class="col-duration">时长</span>
      <span class="col-action"></span>
    </div>
    
    <div class="list-body">
      <div 
        v-for="(song, idx) in songs" 
        :key="song.id"
        class="song-item"
        :class="{ active: song.id === currentId, playing: song.id === currentId }"
        @click="$emit('play', song)"
      >
        <span class="col-index">
          <span v-if="song.id !== currentId" class="idx-num">{{ idx + 1 }}</span>
          <span v-else class="wave">
            <span></span><span></span><span></span>
          </span>
        </span>
        
        <span class="col-info">
          <div class="cover-wrap">
            <img 
              :src="song.cover_url || defaultCover" 
              class="song-cover" 
              alt="cover"
              @error="e => e.target.src = defaultCover"
            />
            <div v-if="song.id === currentId" class="playing-overlay">
              <div class="mini-bar"></div>
              <div class="mini-bar"></div>
              <div class="mini-bar"></div>
            </div>
          </div>
          <div class="song-meta">
            <div class="song-title">{{ song.title }}</div>
            <div class="song-artist">
              <span v-if="song.is_favorite" class="fav-tag">♥</span>
              {{ song.artist }}
            </div>
          </div>
        </span>
        
        <span class="col-album">{{ song.album }}</span>
        <span class="col-duration">{{ song.duration_str }}</span>
        
        <span class="col-action" @click.stop>
          <button 
            class="fav-btn" 
            :class="{ active: song.is_favorite }"
            @click="emit('toggle-favorite', song.id)"
            title="收藏"
          >
            {{ song.is_favorite ? '♥' : '♡' }}
          </button>
          <div class="playlist-menu-wrap">
            <button class="playlist-add-btn" @click="togglePlaylistMenu(song.id)" title="添加到歌单">
              📁
            </button>
            <div v-if="showPlaylistMenuFor === song.id" class="playlist-dropdown">
              <div class="dropdown-title">添加到歌单</div>
              <div
                v-for="pl in playlists"
                :key="pl.id"
                class="dropdown-item"
                @click="handleAddToPlaylist(song.id, pl.id)"
              >
                {{ pl.name }}
              </div>
              <div v-if="playlists.length === 0" class="dropdown-empty">
                暂无歌单，先新建一个
              </div>
            </div>
          </div>
          <button class="delete-btn" @click="emit('delete', song.id)">✕</button>
        </span>
      </div>
    </div>
    
    <div v-if="songs.length === 0" class="empty-tip">
      <div class="empty-icon">🎵</div>
      <div>暂无歌曲，点击右上角上传</div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  songs: Array,
  currentId: Number,
  playlists: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['play', 'delete', 'toggle-favorite', 'add-to-playlist'])

const showPlaylistMenuFor = ref(null)

const togglePlaylistMenu = (songId) => {
  showPlaylistMenuFor.value = showPlaylistMenuFor.value === songId ? null : songId
}

const handleAddToPlaylist = (songId, playlistId) => {
  emit('add-to-playlist', songId, playlistId)
  showPlaylistMenuFor.value = null
}

const defaultCover = 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI0MCIgaGVpZ2h0PSI0MCIgdmlld0JveD0iMCAwIDQwIDQwIiBmaWxsPSIjMzMzIj48cGF0aCBkPSJNMjAgNWMtOC4yNyAwLTE1IDYuNzMtMTUgMTVzNi43MyAxNSAxNSAxNSAxNS02LjczIDE1LTE1UzI4LjI3IDUgMjAgNXptNCAxN2gtNHY0aC00di00aC00di00aDR2LTRoNHY0aDR2NHoiIGZpbGw9IiM2NjYiLz48L3N2Zz4='
</script>

<style scoped>
.song-list {
  flex: 1;
  overflow-y: auto;
  padding-right: 8px;
}

.song-list::-webkit-scrollbar {
  width: 5px;
}

.song-list::-webkit-scrollbar-thumb {
  background: rgba(255,255,255,0.12);
  border-radius: 3px;
}

.list-header {
  display: flex;
  padding: 10px 16px;
  color: rgba(255,255,255,0.35);
  font-size: 11px;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  border-bottom: 1px solid rgba(255,255,255,0.05);
  position: sticky;
  top: 0;
  background: linear-gradient(135deg, #0c1020 0%, #161b2e 100%);
  z-index: 1;
}

.list-body {
  padding: 4px 0;
}

.song-item {
  display: flex;
  align-items: center;
  padding: 8px 12px;
  margin: 2px 4px;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s ease;
  border: 1px solid transparent;
}

.song-item:hover {
  background: rgba(255,255,255,0.04);
  border-color: rgba(255,255,255,0.06);
}

.song-item.active {
  background: linear-gradient(90deg, rgba(233, 69, 96, 0.12), rgba(233, 69, 96, 0.04));
  border-color: rgba(233, 69, 96, 0.15);
}

.col-index {
  width: 36px;
  text-align: center;
  flex-shrink: 0;
}

.idx-num {
  color: rgba(255,255,255,0.3);
  font-size: 13px;
  font-variant-numeric: tabular-nums;
}

.wave {
  display: flex;
  align-items: flex-end;
  justify-content: center;
  gap: 2px;
  height: 16px;
}

.wave span {
  width: 3px;
  background: #e94560;
  border-radius: 2px;
  animation: wave 1s ease-in-out infinite;
}

.wave span:nth-child(1) { height: 8px; animation-delay: 0s; }
.wave span:nth-child(2) { height: 14px; animation-delay: 0.1s; }
.wave span:nth-child(3) { height: 10px; animation-delay: 0.2s; }

@keyframes wave {
  0%, 100% { transform: scaleY(0.6); }
  50% { transform: scaleY(1); }
}

.col-info {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.cover-wrap {
  position: relative;
  width: 44px;
  height: 44px;
  flex-shrink: 0;
}

.song-cover {
  width: 44px;
  height: 44px;
  border-radius: 8px;
  object-fit: cover;
  background: #222;
  box-shadow: 0 4px 12px rgba(0,0,0,0.3);
}

.playing-overlay {
  position: absolute;
  inset: 0;
  background: rgba(0,0,0,0.5);
  border-radius: 8px;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  gap: 2px;
  padding-bottom: 8px;
}

.mini-bar {
  width: 3px;
  background: #e94560;
  border-radius: 1px;
  animation: miniWave 0.8s ease-in-out infinite;
}

.mini-bar:nth-child(1) { height: 10px; animation-delay: 0s; }
.mini-bar:nth-child(2) { height: 16px; animation-delay: 0.15s; }
.mini-bar:nth-child(3) { height: 12px; animation-delay: 0.3s; }

@keyframes miniWave {
  0%, 100% { transform: scaleY(0.5); }
  50% { transform: scaleY(1); }
}

.song-meta {
  min-width: 0;
}

.song-title {
  font-size: 14px;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-weight: 500;
  margin-bottom: 3px;
}

.song-item.active .song-title {
  color: #e94560;
}

.song-artist {
  font-size: 12px;
  color: rgba(255,255,255,0.45);
  display: flex;
  align-items: center;
  gap: 5px;
}

.fav-tag {
  color: #e94560;
  font-size: 10px;
}

.col-album {
  width: 180px;
  font-size: 12px;
  color: rgba(255,255,255,0.4);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  padding-right: 16px;
}

.col-duration {
  width: 56px;
  font-size: 12px;
  color: rgba(255,255,255,0.35);
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.col-action {
  width: 80px;
  text-align: right;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 4px;
  opacity: 0;
  transition: opacity 0.2s;
}

.song-item:hover .col-action {
  opacity: 1;
}

.fav-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: rgba(255,255,255,0.35);
  font-size: 15px;
  padding: 6px;
  border-radius: 6px;
  transition: all 0.2s;
}

.fav-btn:hover {
  color: #e94560;
  background: rgba(233, 69, 96, 0.1);
}

.fav-btn.active {
  color: #e94560;
}

.delete-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: rgba(255,255,255,0.3);
  font-size: 12px;
  padding: 6px;
  border-radius: 6px;
  transition: all 0.2s;
}

.delete-btn:hover {
  color: #ff4444;
  background: rgba(255, 68, 68, 0.1);
}

.playlist-menu-wrap {
  position: relative;
}

.playlist-add-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: rgba(255,255,255,0.35);
  font-size: 13px;
  padding: 6px;
  border-radius: 6px;
  transition: all 0.2s;
}

.playlist-add-btn:hover {
  color: #4dabf7;
  background: rgba(77, 171, 247, 0.1);
}

.playlist-dropdown {
  position: absolute;
  bottom: calc(100% + 8px);
  right: 0;
  width: 160px;
  background: linear-gradient(145deg, #1e2140, #252a4a);
  border: 1px solid rgba(255,255,255,0.12);
  border-radius: 12px;
  padding: 8px;
  box-shadow: 0 10px 40px rgba(0,0,0,0.5);
  z-index: 100;
}

.dropdown-title {
  font-size: 11px;
  color: rgba(255,255,255,0.4);
  padding: 4px 8px 8px;
  border-bottom: 1px solid rgba(255,255,255,0.06);
  margin-bottom: 4px;
}

.dropdown-item {
  padding: 7px 10px;
  border-radius: 6px;
  font-size: 13px;
  color: rgba(255,255,255,0.8);
  cursor: pointer;
  transition: all 0.2s;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.dropdown-item:hover {
  background: rgba(255,255,255,0.08);
  color: #fff;
}

.dropdown-empty {
  padding: 10px;
  font-size: 12px;
  color: rgba(255,255,255,0.3);
  text-align: center;
}

.empty-tip {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  color: rgba(255,255,255,0.3);
  font-size: 14px;
  gap: 12px;
}

.empty-icon {
  font-size: 48px;
  opacity: 0.5;
}
</style>
