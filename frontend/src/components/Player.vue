<template>
  <div class="player-bar">
    <!-- 歌词面板 -->
    <div v-if="showLyrics" class="lyrics-panel">
      <div class="lyrics-header">
        <span>歌词</span>
        <button class="close-lyrics" @click="showLyrics = false">✕</button>
      </div>
      <div class="lyrics-scroll" ref="lyricsScroll">
        <div
          v-for="(line, idx) in parsedLyrics"
          :key="idx"
          class="lyric-line"
          :class="{ active: idx === currentLyricIndex }"
        >
          {{ line.text }}
        </div>
        <div v-if="parsedLyrics.length === 0 && song?.lyrics" class="lyric-line">
          {{ song.lyrics }}
        </div>
        <div v-if="!song?.lyrics && !lyricsLoading" class="lyrics-empty">
          <button class="fetch-btn" @click="getLyrics">🌐 获取歌词</button>
        </div>
        <div v-if="lyricsLoading" class="lyrics-empty">正在获取歌词...</div>
      </div>
    </div>

    <!-- 歌曲信息 -->
    <div class="player-info">
      <div class="cover-wrap" :class="{ rotating: isPlaying }">
        <img 
          :src="song?.cover_url || defaultCover" 
          class="player-cover"
          @error="e => e.target.src = defaultCover"
        />
      </div>
      <div class="player-meta">
        <div class="player-title">{{ song?.title || '未播放' }}</div>
        <div class="player-artist">{{ song?.artist || '-' }}</div>
      </div>
      <button 
        class="lyrics-toggle-btn" 
        :class="{ active: showLyrics }"
        @click="toggleLyrics"
        title="歌词"
      >
        词
      </button>
    </div>

    <!-- 控制区 -->
    <div class="player-controls">
      <div class="control-btns">
        <button class="mode-btn" @click="toggleMode" :title="modeText">
          {{ modeIcon }}
        </button>
        <button class="ctrl-btn prev" @click="$emit('play-prev')">
          <svg viewBox="0 0 24 24" fill="currentColor"><path d="M6 6h2v12H6zm3.5 6l8.5 6V6z"/></svg>
        </button>
        <button class="play-btn" @click="togglePlay">
          <svg v-if="isPlaying" viewBox="0 0 24 24" fill="currentColor">
            <path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>
          </svg>
          <svg v-else viewBox="0 0 24 24" fill="currentColor">
            <path d="M8 5v14l11-7z"/>
          </svg>
        </button>
        <button class="ctrl-btn next" @click="$emit('play-next')">
          <svg viewBox="0 0 24 24" fill="currentColor"><path d="M6 18l8.5-6L6 6v12zM16 6v12h2V6h-2z"/></svg>
        </button>
      </div>
      
      <div class="progress-area">
        <span class="time">{{ formatTime(currentTime) }}</span>
        <div class="progress-bar" ref="progressBar" @click="seek">
          <div class="progress-bg"></div>
          <div class="progress-fill" :style="{ width: progressPercent + '%' }"></div>
          <div class="progress-handle" :style="{ left: progressPercent + '%' }"></div>
        </div>
        <span class="time">{{ song?.duration_str || '00:00' }}</span>
      </div>
    </div>

    <!-- 音量 -->
    <div class="player-volume">
      <button class="vol-icon" @click="toggleMute">
        <svg v-if="isMuted || volume === 0" viewBox="0 0 24 24" fill="currentColor" width="18" height="18">
          <path d="M16.5 12c0-1.77-1.02-3.29-2.5-4.03v2.21l2.45 2.45c.03-.2.05-.41.05-.63zm2.5 0c0 .94-.2 1.82-.54 2.64l1.51 1.51C20.63 14.91 21 13.5 21 12c0-4.28-2.99-7.86-7-8.77v2.06c2.89.86 5 3.54 5 6.71zM4.27 3L3 4.27 7.73 9H3v6h4l5 5v-6.73l4.25 4.25c-.67.52-1.42.93-2.25 1.18v2.06c1.38-.31 2.63-.95 3.69-1.81L19.73 21 21 19.73 4.27 3zM12 4L9.91 6.09 12 8.18V4z"/>
        </svg>
        <svg v-else-if="volume < 50" viewBox="0 0 24 24" fill="currentColor" width="18" height="18">
          <path d="M18.5 12c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02zM5 9v6h4l5 5V4L9 9H5z"/>
        </svg>
        <svg v-else viewBox="0 0 24 24" fill="currentColor" width="18" height="18">
          <path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02zM14 3.23v2.06c2.89.86 5 3.54 5 6.71s-2.11 5.85-5 6.71v2.06c4.01-.91 7-4.49 7-8.77s-2.99-7.86-7-8.77z"/>
        </svg>
      </button>
      <div class="vol-slider-wrap">
        <input 
          type="range" 
          min="0" 
          max="100" 
          v-model="volume"
          @input="handleVolume"
        />
      </div>
    </div>

    <!-- 隐藏音频元素 -->
    <audio 
      ref="audioEl"
      :src="playUrl"
      @timeupdate="onTimeUpdate"
      @ended="onEnded"
      @loadedmetadata="onLoaded"
    ></audio>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick, onMounted, onBeforeUnmount } from 'vue'
import { getPlayUrl, fetchLyrics } from '../api'

const props = defineProps({
  song: Object,
  songs: Array
})

const emit = defineEmits(['play-next', 'play-prev'])

const audioEl = ref(null)
const progressBar = ref(null)
const lyricsScroll = ref(null)
const isPlaying = ref(false)
const currentTime = ref(0)
const duration = ref(0)
const volume = ref(80)
const isMuted = ref(false)
const lastVolume = ref(80)
const playMode = ref(0)
const showLyrics = ref(false)
const parsedLyrics = ref([])
const currentLyricIndex = ref(-1)
const lyricsLoading = ref(false)

const playUrl = computed(() => {
  return props.song ? getPlayUrl(props.song.id) : ''
})

const progressPercent = computed(() => {
  if (!duration.value) return 0
  return (currentTime.value / duration.value) * 100
})

const modeIcon = computed(() => {
  return ['🔁', '🔀', '🔂'][playMode.value]
})

const modeText = computed(() => {
  return ['顺序播放', '随机播放', '单曲循环'][playMode.value]
})

const defaultCover = 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI1MCIgaGVpZ2h0PSI1MCIgdmlld0JveD0iMCAwIDUwIDUwIiBmaWxsPSIjMzMzIj48cGF0aCBkPSJNMjUgNWMtMTEuMDUgMC0yMCA4Ljk1LTIwIDIwczguOTUgMjAgMjAgMjAgMjAtOC45NSAyMC0yMFMzNi4wNSA1IDI1IDV6bTUgMjVoLTV2NWgtNXYtNWgtNXYtNWg1di01aDV2NWg1djV6IiBmaWxsPSIjNjY2Ii8+PC9zdmc+'

const LS_VOLUME = 'music_player_volume'
const LS_SONG_ID = 'music_player_song_id'
const LS_CURRENT_TIME = 'music_player_current_time'
let lastSaveTime = 0

const saveToStorage = () => {
  if (props.song) {
    localStorage.setItem(LS_SONG_ID, String(props.song.id))
    localStorage.setItem(LS_CURRENT_TIME, String(currentTime.value))
  }
  localStorage.setItem(LS_VOLUME, String(volume.value))
}

watch(() => props.song, (newSong, oldSong) => {
  if (newSong && audioEl.value) {
    isPlaying.value = false
    currentTime.value = 0
    currentLyricIndex.value = -1
    
    localStorage.setItem(LS_SONG_ID, String(newSong.id))
    
    if (oldSong && oldSong.id !== newSong.id) {
      localStorage.setItem(LS_CURRENT_TIME, '0')
    }
    
    if (newSong.lyrics) {
      parsedLyrics.value = parseLRC(newSong.lyrics)
    } else {
      parsedLyrics.value = []
    }
    
    setTimeout(() => {
      audioEl.value.load()
      audioEl.value.play().then(() => {
        isPlaying.value = true
      }).catch(() => {})
    }, 50)
  }
})

const toggleLyrics = () => {
  showLyrics.value = !showLyrics.value
  if (showLyrics.value && !props.song?.lyrics && parsedLyrics.value.length === 0) {
    getLyrics()
  }
}

const getLyrics = async () => {
  if (!props.song || lyricsLoading.value) return
  lyricsLoading.value = true
  try {
    const res = await fetchLyrics(props.song.id)
    const lyricsText = res.data.data.lyrics
    parsedLyrics.value = parseLRC(lyricsText)
    props.song.lyrics = lyricsText
  } catch (e) {
    alert(e.response?.data?.message || '获取歌词失败')
  } finally {
    lyricsLoading.value = false
  }
}

const parseLRC = (text) => {
  if (!text) return []
  const lines = text.split('\n')
  const result = []
  const timeRegex = /\[(\d{2}):(\d{2})(?:\.(\d{2,3}))?\]/
  
  lines.forEach(line => {
    const match = line.match(timeRegex)
    if (match) {
      const min = parseInt(match[1])
      const sec = parseInt(match[2])
      const ms = match[3] ? parseInt(match[3].padEnd(3, '0')) : 0
      const time = min * 60 + sec + ms / 1000
      const textContent = line.replace(/\[\d{2}:\d{2}(?:\.\d{2,3})?\]/g, '').trim()
      if (textContent) {
        result.push({ time, text: textContent })
      }
    }
  })
  
  return result.sort((a, b) => a.time - b.time)
}

const updateLyricIndex = () => {
  if (parsedLyrics.value.length === 0) return
  const time = currentTime.value
  let idx = parsedLyrics.value.findIndex((line, i) => {
    const next = parsedLyrics.value[i + 1]
    return time >= line.time && (!next || time < next.time)
  })
  if (idx === -1) {
    idx = parsedLyrics.value.findIndex(line => line.time > time) - 1
  }
  if (idx < 0) idx = 0
  if (idx !== currentLyricIndex.value) {
    currentLyricIndex.value = idx
    nextTick(() => {
      const container = lyricsScroll.value
      const activeLine = container?.querySelector('.lyric-line.active')
      if (container && activeLine) {
        const containerHeight = container.clientHeight
        const lineTop = activeLine.offsetTop
        const lineHeight = activeLine.clientHeight
        container.scrollTop = lineTop - containerHeight / 2 + lineHeight / 2
      }
    })
  }
}

const togglePlay = () => {
  if (!audioEl.value || !props.song) return
  if (isPlaying.value) {
    audioEl.value.pause()
    isPlaying.value = false
  } else {
    audioEl.value.play().then(() => {
      isPlaying.value = true
    }).catch(() => {})
  }
}

const toggleMode = () => {
  playMode.value = (playMode.value + 1) % 3
}

const toggleMute = () => {
  if (!audioEl.value) return
  if (isMuted.value) {
    volume.value = lastVolume.value || 80
    isMuted.value = false
  } else {
    lastVolume.value = volume.value
    volume.value = 0
    isMuted.value = true
  }
  handleVolume()
}

const seek = (e) => {
  if (!audioEl.value || !duration.value) return
  const rect = progressBar.value.getBoundingClientRect()
  const percent = (e.clientX - rect.left) / rect.width
  audioEl.value.currentTime = percent * duration.value
}

const handleVolume = () => {
  if (audioEl.value) {
    audioEl.value.volume = volume.value / 100
    isMuted.value = volume.value === 0
    localStorage.setItem(LS_VOLUME, String(volume.value))
  }
}

const onTimeUpdate = () => {
  if (audioEl.value) {
    currentTime.value = audioEl.value.currentTime
    updateLyricIndex()
    
    const now = Date.now()
    if (now - lastSaveTime > 2000) {
      lastSaveTime = now
      localStorage.setItem(LS_CURRENT_TIME, String(currentTime.value))
    }
  }
}

const onLoaded = () => {
  if (audioEl.value) {
    duration.value = audioEl.value.duration || props.song?.duration || 0
    
    const savedTime = localStorage.getItem(LS_CURRENT_TIME)
    const savedSongId = localStorage.getItem(LS_SONG_ID)
    if (savedTime && savedSongId && props.song && String(props.song.id) === savedSongId) {
      const time = parseFloat(savedTime)
      if (time > 0 && time < duration.value - 1) {
        audioEl.value.currentTime = time
        currentTime.value = time
      }
    }
  }
}

const onEnded = () => {
  if (playMode.value === 2) {
    audioEl.value.currentTime = 0
    audioEl.value.play()
  } else if (playMode.value === 1) {
    if (props.songs.length > 0) {
      emit('play-next')
    }
  } else {
    emit('play-next')
  }
}

const formatTime = (sec) => {
  if (!sec || isNaN(sec)) return '00:00'
  const m = Math.floor(sec / 60)
  const s = Math.floor(sec % 60)
  return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`
}

onMounted(() => {
  const savedVol = localStorage.getItem(LS_VOLUME)
  if (savedVol !== null) {
    volume.value = parseInt(savedVol)
    if (audioEl.value) {
      audioEl.value.volume = volume.value / 100
    }
  }
})

onBeforeUnmount(() => {
  saveToStorage()
})

defineExpose({ togglePlay })
</script>

<style scoped>
.player-bar {
  position: relative;
  display: flex;
  align-items: center;
  padding: 12px 24px;
  background: rgba(10, 12, 28, 0.95);
  border-top: 1px solid rgba(255,255,255,0.06);
  gap: 24px;
  backdrop-filter: blur(20px);
  flex-shrink: 0;
}

/* 歌词面板 */
.lyrics-panel {
  position: absolute;
  bottom: 100%;
  right: 24px;
  width: 400px;
  height: 320px;
  background: rgba(18, 20, 40, 0.98);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 16px 16px 0 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-shadow: 0 -8px 32px rgba(0,0,0,0.4);
}

.lyrics-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 20px;
  border-bottom: 1px solid rgba(255,255,255,0.06);
  font-size: 14px;
  color: rgba(255,255,255,0.8);
  font-weight: 600;
}

.close-lyrics {
  background: none;
  border: none;
  color: rgba(255,255,255,0.4);
  cursor: pointer;
  font-size: 14px;
  padding: 4px;
  border-radius: 4px;
  transition: all 0.2s;
}

.close-lyrics:hover {
  color: #fff;
  background: rgba(255,255,255,0.1);
}

.lyrics-scroll {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  text-align: center;
  scroll-behavior: smooth;
}

.lyrics-scroll::-webkit-scrollbar {
  width: 4px;
}

.lyrics-scroll::-webkit-scrollbar-thumb {
  background: rgba(255,255,255,0.15);
  border-radius: 2px;
}

.lyric-line {
  padding: 8px 0;
  font-size: 14px;
  color: rgba(255,255,255,0.45);
  transition: all 0.4s ease;
  line-height: 1.7;
}

.lyric-line.active {
  color: #e94560;
  font-size: 17px;
  font-weight: 600;
  text-shadow: 0 0 20px rgba(233, 69, 96, 0.3);
}

.lyrics-empty {
  padding: 60px 0;
  color: rgba(255,255,255,0.4);
  font-size: 13px;
}

.fetch-btn {
  padding: 10px 24px;
  border-radius: 24px;
  border: 1px solid rgba(255,255,255,0.15);
  background: rgba(233, 69, 96, 0.15);
  color: #e94560;
  cursor: pointer;
  font-size: 13px;
  transition: all 0.3s;
}

.fetch-btn:hover {
  background: rgba(233, 69, 96, 0.25);
  transform: translateY(-1px);
}

/* 歌曲信息 */
.player-info {
  display: flex;
  align-items: center;
  gap: 14px;
  width: 260px;
  min-width: 0;
}

.cover-wrap {
  position: relative;
  width: 52px;
  height: 52px;
  flex-shrink: 0;
}

.cover-wrap.rotating .player-cover {
  animation: rotateCover 8s linear infinite;
}

@keyframes rotateCover {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.player-cover {
  width: 52px;
  height: 52px;
  border-radius: 50%;
  object-fit: cover;
  background: #222;
  border: 2px solid rgba(255,255,255,0.08);
  box-shadow: 0 4px 16px rgba(0,0,0,0.4);
  transition: transform 0.3s;
}

.player-meta {
  min-width: 0;
  flex: 1;
}

.player-title {
  font-size: 14px;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-weight: 600;
  margin-bottom: 3px;
}

.player-artist {
  font-size: 12px;
  color: rgba(255,255,255,0.5);
}

.lyrics-toggle-btn {
  width: 30px;
  height: 30px;
  border-radius: 8px;
  border: 1px solid rgba(255,255,255,0.12);
  background: rgba(255,255,255,0.05);
  color: rgba(255,255,255,0.5);
  cursor: pointer;
  font-size: 12px;
  font-weight: 600;
  transition: all 0.3s;
  flex-shrink: 0;
}

.lyrics-toggle-btn:hover {
  background: rgba(255,255,255,0.1);
}

.lyrics-toggle-btn.active {
  border-color: #e94560;
  color: #e94560;
  background: rgba(233, 69, 96, 0.15);
}

/* 控制区 */
.player-controls {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  max-width: 540px;
}

.control-btns {
  display: flex;
  align-items: center;
  gap: 20px;
}

.mode-btn {
  background: none;
  border: none;
  color: rgba(255,255,255,0.5);
  cursor: pointer;
  font-size: 13px;
  padding: 6px;
  border-radius: 6px;
  transition: all 0.2s;
}

.mode-btn:hover {
  color: #fff;
  background: rgba(255,255,255,0.08);
}

.ctrl-btn {
  background: none;
  border: none;
  color: rgba(255,255,255,0.7);
  cursor: pointer;
  padding: 6px;
  border-radius: 50%;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
}

.ctrl-btn svg {
  width: 22px;
  height: 22px;
}

.ctrl-btn:hover {
  color: #fff;
  background: rgba(255,255,255,0.08);
}

.play-btn {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  border: none;
  background: linear-gradient(135deg, #e94560, #ff6b6b);
  color: #fff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 20px rgba(233, 69, 96, 0.4);
  transition: all 0.3s;
}

.play-btn:hover {
  transform: scale(1.08);
  box-shadow: 0 6px 28px rgba(233, 69, 96, 0.5);
}

.play-btn:active {
  transform: scale(0.95);
}

.play-btn svg {
  width: 22px;
  height: 22px;
}

.progress-area {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
}

.time {
  font-size: 11px;
  color: rgba(255,255,255,0.4);
  width: 38px;
  text-align: center;
  font-variant-numeric: tabular-nums;
  font-weight: 500;
}

.progress-bar {
  flex: 1;
  height: 16px;
  cursor: pointer;
  position: relative;
  display: flex;
  align-items: center;
}

.progress-bg {
  position: absolute;
  width: 100%;
  height: 4px;
  background: rgba(255,255,255,0.1);
  border-radius: 2px;
}

.progress-fill {
  position: absolute;
  height: 4px;
  background: linear-gradient(90deg, #e94560, #ff6b6b);
  border-radius: 2px;
  transition: width 0.1s linear;
}

.progress-handle {
  position: absolute;
  width: 12px;
  height: 12px;
  background: #fff;
  border-radius: 50%;
  box-shadow: 0 2px 8px rgba(0,0,0,0.3);
  transform: translate(-50%, 0) scale(0);
  transition: transform 0.2s;
  top: 2px;
}

.progress-bar:hover .progress-handle {
  transform: translate(-50%, 0) scale(1);
}

/* 音量 */
.player-volume {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 140px;
}

.vol-icon {
  background: none;
  border: none;
  color: rgba(255,255,255,0.5);
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.vol-icon:hover {
  color: #fff;
  background: rgba(255,255,255,0.08);
}

.vol-slider-wrap {
  flex: 1;
  height: 16px;
  display: flex;
  align-items: center;
}

.vol-slider-wrap input[type="range"] {
  width: 100%;
  -webkit-appearance: none;
  height: 4px;
  background: rgba(255,255,255,0.1);
  border-radius: 2px;
  outline: none;
  cursor: pointer;
}

.vol-slider-wrap input[type="range"]::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 12px;
  height: 12px;
  background: #fff;
  border-radius: 50%;
  cursor: pointer;
  box-shadow: 0 2px 6px rgba(0,0,0,0.3);
  transition: transform 0.2s;
}

.vol-slider-wrap input[type="range"]::-webkit-slider-thumb:hover {
  transform: scale(1.2);
}
</style>
