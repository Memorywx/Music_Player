<template>
  <div class="upload-wrap">
    <input 
      type="file" 
      ref="fileInput" 
      accept=".mp3" 
      multiple
      @change="handleFileSelect"
      style="display: none"
    />
    <button class="upload-btn" @click="openFilePicker">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
        <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M17 8l-5-5-5 5M12 3v12"/>
      </svg>
      <span>上传歌曲</span>
    </button>
    <div v-if="uploading" class="upload-tip">
      上传中 {{ currentIndex + 1 }} / {{ fileQueue.length }}
    </div>

    <!-- 元数据编辑弹窗 - 用 Teleport 传送到 body，避免被父元素遮挡 -->
    <Teleport to="body">
      <div v-if="showMetaDialog" class="meta-dialog-overlay" @click.self="cancelQueue">
        <div class="meta-dialog">
          <div class="meta-dialog-header">
            <h3>完善歌曲信息</h3>
            <span class="meta-progress">{{ currentIndex + 1 }} / {{ fileQueue.length }}</span>
          </div>
          <p class="meta-filename">{{ currentFile?.name }}</p>
          <div class="meta-field">
            <label>歌名 <span class="required">*</span></label>
            <input v-model="metaForm.title" placeholder="输入歌名" @keydown.enter="confirmUpload" />
          </div>
          <div class="meta-field">
            <label>歌手</label>
            <input v-model="metaForm.artist" placeholder="输入歌手" @keydown.enter="confirmUpload" />
          </div>
          <div class="meta-field">
            <label>专辑</label>
            <input v-model="metaForm.album" placeholder="输入专辑（可选）" @keydown.enter="confirmUpload" />
          </div>
          <div class="meta-actions">
            <button class="btn-skip" @click="skipCurrent">跳过</button>
            <button class="btn-cancel" @click="cancelQueue">全部取消</button>
            <button class="btn-confirm" @click="confirmUpload">
              {{ currentIndex < fileQueue.length - 1 ? '上传并继续' : '确认上传' }}
            </button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { uploadSong } from '../api'

const emit = defineEmits(['upload-success'])
const uploading = ref(false)
const showMetaDialog = ref(false)
const fileQueue = ref([])
const currentIndex = ref(0)
const currentFile = ref(null)
const metaForm = ref({ title: '', artist: '', album: '' })
const fileInput = ref(null)

const openFilePicker = () => {
  if (fileInput.value) {
    fileInput.value.value = ''
    fileInput.value.click()
  }
}

const handleFileSelect = (e) => {
  const files = Array.from(e.target.files).filter(f => f.name.toLowerCase().endsWith('.mp3'))
  if (files.length === 0) {
    alert('请选择 MP3 文件')
    return
  }
  
  fileQueue.value = files
  currentIndex.value = 0
  startNextUpload()
}

const startNextUpload = () => {
  if (currentIndex.value >= fileQueue.value.length) {
    showMetaDialog.value = false
    uploading.value = false
    fileQueue.value = []
    currentFile.value = null
    emit('upload-success')
    return
  }
  
  const file = fileQueue.value[currentIndex.value]
  currentFile.value = file
  uploading.value = true
  
  const rawName = file.name.replace(/\.mp3$/i, '')
  const looksLikeHash = rawName.length > 30 && /[0-9a-f]{10,}/i.test(rawName)
  
  metaForm.value = {
    title: looksLikeHash ? '' : rawName,
    artist: '',
    album: ''
  }
  
  showMetaDialog.value = true
}

const skipCurrent = () => {
  currentIndex.value++
  startNextUpload()
}

const cancelQueue = () => {
  showMetaDialog.value = false
  uploading.value = false
  fileQueue.value = []
  currentFile.value = null
}

const confirmUpload = async () => {
  if (!metaForm.value.title.trim()) {
    alert('请填写歌名')
    return
  }
  
  try {
    const formData = new FormData()
    formData.append('file', currentFile.value)
    formData.append('title', metaForm.value.title.trim())
    formData.append('artist', metaForm.value.artist.trim() || '未知歌手')
    formData.append('album', metaForm.value.album.trim() || '未知专辑')
    
    await uploadSong(formData)
    
    currentIndex.value++
    startNextUpload()
  } catch (err) {
    alert(err.response?.data?.message || '上传失败')
  }
}
</script>

<style scoped>
.upload-wrap {
  display: flex;
  align-items: center;
  gap: 10px;
  position: relative;
}

.upload-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 9px 18px;
  border-radius: 24px;
  border: none;
  background: linear-gradient(135deg, #e94560, #ff6b6b);
  color: #fff;
  cursor: pointer;
  font-size: 13px;
  font-weight: 600;
  transition: all 0.3s;
  box-shadow: 0 4px 15px rgba(233, 69, 96, 0.35);
}

.upload-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 20px rgba(233, 69, 96, 0.45);
}

.upload-btn:active {
  transform: translateY(0);
}

.upload-tip {
  font-size: 12px;
  color: rgba(255,255,255,0.5);
}

/* 弹窗 */
.meta-dialog-overlay {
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

.meta-dialog {
  position: relative;
  z-index: 1;
  margin: auto;
  background: linear-gradient(145deg, #1a1e38, #222745);
  padding: 32px;
  border-radius: 20px;
  width: 440px;
  max-width: 90vw;
  max-height: calc(100vh - 120px);
  overflow-y: auto;
  box-shadow: 
    0 25px 80px rgba(0,0,0,0.7),
    0 0 0 1px rgba(255,255,255,0.12);
  border: 1px solid rgba(255,255,255,0.15);
}

@keyframes dialogPop {
  from { 
    opacity: 0; 
    transform: scale(0.9) translateY(20px); 
  }
  to { 
    opacity: 1; 
    transform: scale(1) translateY(0); 
  }
}

.meta-dialog-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.meta-dialog h3 {
  color: #fff;
  font-size: 18px;
  font-weight: 700;
  letter-spacing: -0.3px;
}

.meta-progress {
  font-size: 12px;
  color: rgba(255,255,255,0.5);
  background: rgba(255,255,255,0.08);
  padding: 5px 12px;
  border-radius: 20px;
  font-weight: 600;
}

.meta-filename {
  font-size: 12px;
  color: rgba(255,255,255,0.35);
  margin-bottom: 24px;
  padding: 8px 12px;
  background: rgba(0,0,0,0.2);
  border-radius: 8px;
  word-break: break-all;
  border: 1px solid rgba(255,255,255,0.05);
}

.meta-field {
  margin-bottom: 18px;
}

.meta-field label {
  display: block;
  font-size: 13px;
  color: rgba(255,255,255,0.6);
  margin-bottom: 8px;
  font-weight: 500;
}

.meta-field .required {
  color: #e94560;
  margin-left: 2px;
}

.meta-field input {
  width: 100%;
  padding: 12px 16px;
  border-radius: 12px;
  border: 1px solid rgba(255,255,255,0.1);
  background: rgba(0,0,0,0.2);
  color: #fff;
  outline: none;
  font-size: 15px;
  transition: all 0.3s;
}

.meta-field input::placeholder {
  color: rgba(255,255,255,0.25);
}

.meta-field input:focus {
  border-color: rgba(233, 69, 96, 0.6);
  background: rgba(0,0,0,0.3);
  box-shadow: 0 0 0 4px rgba(233, 69, 96, 0.1);
}

.meta-actions {
  display: flex;
  gap: 10px;
  margin-top: 28px;
}

.meta-actions button {
  padding: 11px 18px;
  border-radius: 12px;
  border: none;
  cursor: pointer;
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
  transition: all 0.2s;
}

.btn-skip {
  background: rgba(255,255,255,0.06);
  color: rgba(255,255,255,0.5);
  border: 1px solid rgba(255,255,255,0.1);
}

.btn-skip:hover {
  background: rgba(255,255,255,0.1);
  color: rgba(255,255,255,0.9);
}

.btn-cancel {
  background: rgba(255,255,255,0.06);
  color: rgba(255,255,255,0.6);
  border: 1px solid rgba(255,255,255,0.1);
}

.btn-cancel:hover {
  background: rgba(255, 68, 68, 0.15);
  color: #ff6b6b;
  border-color: rgba(255, 68, 68, 0.3);
}

.btn-confirm {
  flex: 1;
  background: linear-gradient(135deg, #e94560, #ff6b6b);
  color: #fff;
  box-shadow: 0 4px 20px rgba(233, 69, 96, 0.35);
}

.btn-confirm:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 28px rgba(233, 69, 96, 0.45);
}
</style>
