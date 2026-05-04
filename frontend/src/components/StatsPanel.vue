<template>
  <div class="stats-panel" v-if="visible">
    <div class="stats-header">
      <h3>📊 播放统计</h3>
      <div class="total-plays">
        <span class="num">{{ stats?.total_plays || 0 }}</span>
        <span class="label">次播放</span>
      </div>
    </div>
    
    <div class="stats-grid">
      <!-- 播放排行 -->
      <div class="stat-card">
        <div class="card-title">🏆 播放排行 Top 10</div>
        <div ref="rankChart" class="chart"></div>
      </div>
      
      <!-- 歌手分布 -->
      <div class="stat-card">
        <div class="card-title">🎤 歌手分布</div>
        <div ref="pieChart" class="chart"></div>
      </div>
      
      <!-- 时段分布 -->
      <div class="stat-card full-width">
        <div class="card-title">⏰ 听歌时段分布</div>
        <div ref="hourChart" class="chart"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  visible: Boolean,
  stats: Object
})

const rankChart = ref(null)
const pieChart = ref(null)
const hourChart = ref(null)

let rankInstance = null
let pieInstance = null
let hourInstance = null

const initCharts = () => {
  if (!props.stats) return
  
  const { top_songs, artist_distribution, hourly_distribution } = props.stats
  
  // 排行柱状图
  if (rankChart.value) {
    if (!rankInstance) rankInstance = echarts.init(rankChart.value)
    rankInstance.setOption({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
      xAxis: { 
        type: 'category', 
        data: top_songs?.map(s => s.title) || [],
        axisLabel: { color: 'rgba(255,255,255,0.5)', rotate: 30, fontSize: 11 }
      },
      yAxis: { 
        type: 'value',
        axisLabel: { color: 'rgba(255,255,255,0.5)' },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }
      },
      series: [{
        type: 'bar',
        data: top_songs?.map(s => s.play_count) || [],
        itemStyle: {
          borderRadius: [4, 4, 0, 0],
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#e94560' },
            { offset: 1, color: 'rgba(233, 69, 96, 0.3)' }
          ])
        }
      }]
    })
  }
  
  // 歌手饼图
  if (pieChart.value) {
    if (!pieInstance) pieInstance = echarts.init(pieChart.value)
    pieInstance.setOption({
      tooltip: { trigger: 'item' },
      legend: { 
        orient: 'vertical', 
        right: 10, 
        top: 'center',
        textStyle: { color: 'rgba(255,255,255,0.6)', fontSize: 11 }
      },
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['35%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: { borderRadius: 6, borderColor: '#1a1e38', borderWidth: 2 },
        label: { show: false },
        data: artist_distribution || []
      }]
    })
  }
  
  // 时段折线图
  if (hourChart.value) {
    if (!hourInstance) hourInstance = echarts.init(hourChart.value)
    hourInstance.setOption({
      tooltip: { trigger: 'axis' },
      grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
      xAxis: {
        type: 'category',
        data: hourly_distribution?.map(h => `${h.hour}:00`) || [],
        axisLabel: { color: 'rgba(255,255,255,0.5)', fontSize: 11 }
      },
      yAxis: {
        type: 'value',
        axisLabel: { color: 'rgba(255,255,255,0.5)' },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }
      },
      series: [{
        type: 'line',
        smooth: true,
        data: hourly_distribution?.map(h => h.count) || [],
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(233, 69, 96, 0.3)' },
            { offset: 1, color: 'rgba(233, 69, 96, 0)' }
          ])
        },
        lineStyle: { color: '#e94560', width: 2 },
        itemStyle: { color: '#e94560' },
        symbol: 'circle',
        symbolSize: 6
      }]
    })
  }
}

watch(() => props.visible, (v) => {
  if (v) {
    nextTick(() => initCharts())
  }
})

watch(() => props.stats, () => {
  if (props.visible) {
    nextTick(() => initCharts())
  }
}, { deep: true })

onMounted(() => {
  if (props.visible) initCharts()
  window.addEventListener('resize', () => {
    rankInstance?.resize()
    pieInstance?.resize()
    hourInstance?.resize()
  })
})
</script>

<style scoped>
.stats-panel {
  flex: 1;
  overflow-y: auto;
  padding-right: 8px;
}

.stats-panel::-webkit-scrollbar {
  width: 5px;
}

.stats-panel::-webkit-scrollbar-thumb {
  background: rgba(255,255,255,0.12);
  border-radius: 3px;
}

.stats-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 8px 20px 4px;
}

.stats-header h3 {
  font-size: 15px;
  color: rgba(255,255,255,0.9);
  font-weight: 600;
}

.total-plays {
  display: flex;
  align-items: baseline;
  gap: 6px;
}

.total-plays .num {
  font-size: 28px;
  font-weight: 700;
  color: #e94560;
  line-height: 1;
}

.total-plays .label {
  font-size: 13px;
  color: rgba(255,255,255,0.5);
}

.stats-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  padding: 0 4px;
}

.stat-card {
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 14px;
  padding: 16px;
}

.stat-card.full-width {
  grid-column: 1 / -1;
}

.card-title {
  font-size: 13px;
  color: rgba(255,255,255,0.7);
  font-weight: 600;
  margin-bottom: 12px;
}

.chart {
  width: 100%;
  height: 220px;
}

.stat-card.full-width .chart {
  height: 200px;
}
</style>
