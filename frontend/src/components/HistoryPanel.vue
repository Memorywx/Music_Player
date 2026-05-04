<template>
  <div class="history-panel" v-if="visible">
    <div class="history-header">
      <span class="history-title">🕐 最近播放</span>
      <button class="clear-btn" @click="$emit('clear')" title="清空历史">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14">
          <path d="M3 6h18M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2"/>
        </svg>
      </button>
    </div>
    <div class="history-list">
      <div
        v-for="(song, idx) in historySongs"
        :key="song.id"
        class="history-item"
        :class="{ active: song.id === currentId }"
        @click="$emit('play', song)"
      >
        <span class="history-rank">{{ idx + 1 }}</span>
        <img 
          :src="song.cover_url || defaultCover" 
          class="history-cover"
          @error="e => e.target.src = defaultCover"
        />
        <div class="history-meta">
          <div class="history-name">{{ song.title }}</div>
          <div class="history-artist">{{ song.artist }}</div>
        </div>
      </div>
      <div v-if="historySongs.length === 0" class="history-empty">
        <div class="empty-icon">🎧</div>
        <div>暂无播放记录</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  visible: Boolean,
  historyIds: Array,
  songs: Array,
  currentId: Number
})

defineEmits(['play', 'clear'])

const historySongs = computed(() => {
  return props.historyIds
    .map(id => props.songs.find(s => s.id === id))
    .filter(Boolean)
})

const defaultCover = 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI0MCIgaGVpZ2h0PSI0MCIgdmlld0JveD0iMCAwIDQwIDQwIiBmaWxsPSIjMzMzIj48cGF0aCBkPSJNMjAgNWMtOC4yNyAwLTE1IDYuNzMtMTUgMTVzNi43MyAxNSAxNSAxNSAxNS02LjczIDE1LTE1UzI4LjI3IDUgMjAgNXptNCAxN2gtNHY0aC00di00aC00di00aDR2LTRoNHY0aDR2NHoiIGZpbGw9IiM2NjYiLz48L3N2Zz4='
</script>

<style scoped>
.history-panel {
  width: 220px;
  min-width: 220px;
  background: rgba(255,255,255,0.02);
  border-left: 1px solid rgba(255,255,255,0.05);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  border-bottom: 1px solid rgba(255,255,255,0.05);
}

.history-title {
  font-size: 13px;
  color: rgba(255,255,255,0.8);
  font-weight: 600;
  letter-spacing: 0.3px;
}

.clear-btn {
  background: none;
  border: none;
  color: rgba(255,255,255,0.35);
  cursor: pointer;
  padding: 6px;
  border-radius: 6px;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
}

.clear-btn:hover {
  color: #e94560;
  background: rgba(233, 69, 96, 0.1);
}

.history-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.history-list::-webkit-scrollbar {
  width: 4px;
}

.history-list::-webkit-scrollbar-thumb {
  background: rgba(255,255,255,0.1);
  border-radius: 2px;
}

.history-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.25s ease;
  border: 1px solid transparent;
}

.history-item:hover {
  background: rgba(255,255,255,0.04);
  border-color: rgba(255,255,255,0.06);
}

.history-item.active {
  background: linear-gradient(90deg, rgba(233, 69, 96, 0.12), rgba(233, 69, 96, 0.04));
  border-color: rgba(233, 69, 96, 0.12);
}

.history-rank {
  width: 18px;
  text-align: center;
  font-size: 11px;
  color: rgba(255,255,255,0.25);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  flex-shrink: 0;
}

.history-cover {
  width: 36px;
  height: 36px;
  border-radius: 6px;
  object-fit: cover;
  background: #333;
  flex-shrink: 0;
  box-shadow: 0 2px 8px rgba(0,0,0,0.3);
}

.history-meta {
  min-width: 0;
  flex: 1;
}

.history-name {
  font-size: 12px;
  color: rgba(255,255,255,0.85);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-weight: 500;
  margin-bottom: 2px;
}

.history-artist {
  font-size: 11px;
  color: rgba(255,255,255,0.4);
}

.history-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 50px 0;
  color: rgba(255,255,255,0.25);
  font-size: 12px;
  gap: 8px;
}

.empty-icon {
  font-size: 28px;
  opacity: 0.6;
}
</style>
