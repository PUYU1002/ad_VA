<template>
  <div class="platform-chart">
    <div class="chart-header">
      <h3>平台分布对比</h3>
      <div class="chart-controls">
        <el-radio-group v-model="chartType" size="small">
          <el-radio-button label="pie">饼图</el-radio-button>
          <el-radio-button label="bar">柱状图</el-radio-button>
        </el-radio-group>
      </div>
    </div>
    <div ref="chartContainer" class="chart-container"></div>
    <div class="chart-legend" v-if="chartType === 'pie'">
      <div class="legend-tip">
        💡 左键筛选 | 右键下钻
      </div>
      <div class="legend-items">
        <div 
          v-for="(item, index) in platformData" 
          :key="item.platform"
          class="legend-item"
          @click="filterPlatform(item.platform)"
          @contextmenu.prevent="drillDownPlatform(item.platform)"
          :class="{ disabled: !item.visible }"
        >
          <div 
            class="legend-color" 
            :style="{ backgroundColor: item.color }"
          ></div>
          <span class="legend-label">{{ item.platform }}</span>
          <span class="legend-count">({{ item.count }})</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, computed } from 'vue'
import * as d3 from 'd3'

const props = defineProps({
  data: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['platformFilter', 'platformDrillDown'])

const chartContainer = ref(null)
const chartType = ref('pie')

// 计算平台数据
const platformData = ref([])

// 颜色方案 - 现代化配色
const colorScheme = [
  '#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de',
  '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc', '#5d7092'
]

// 更新平台数据
const updatePlatformData = () => {
  const platformCounts = {}
  props.data.forEach(item => {
    const platform = item.platform || '未知平台'
    platformCounts[platform] = (platformCounts[platform] || 0) + 1
  })

  platformData.value = Object.entries(platformCounts)
    .map(([platform, count], index) => ({
      platform,
      count,
      percentage: (count / props.data.length * 100).toFixed(1),
      color: colorScheme[index % colorScheme.length],
      visible: true
    }))
    .sort((a, b) => b.count - a.count)
}

// 筛选平台（隐藏/显示）
const filterPlatform = (platform) => {
  const item = platformData.value.find(p => p.platform === platform)
  if (item) {
    item.visible = !item.visible
    drawChart()
    // 发送筛选事件 - 只用于UI反馈，不用于数据筛选
    emit('platformFilter', { platform, visible: item.visible })
  }
}

// 下钻平台（查看详情）
const drillDownPlatform = (platform) => {
  // 发送下钻事件
  emit('platformDrillDown', { platform })
}

// 绘制饼图
const drawPieChart = () => {
  if (!chartContainer.value || platformData.value.length === 0) return

  // 清空容器
  d3.select(chartContainer.value).selectAll('*').remove()

  const containerRect = chartContainer.value.getBoundingClientRect()
  const width = Math.max(300, containerRect.width - 40)
  const height = Math.max(200, containerRect.height - 80)
  const radius = Math.min(width, height) / 2 - 30

  const svg = d3.select(chartContainer.value)
    .append('svg')
    .attr('width', width)
    .attr('height', height)

  const g = svg.append('g')
    .attr('transform', `translate(${width / 2}, ${height / 2})`)

  const pie = d3.pie()
    .value(d => d.visible ? d.count : 0)
    .sort(null)

  const arc = d3.arc()
    .innerRadius(0)
    .outerRadius(radius)

  const arcs = g.selectAll('.arc')
    .data(pie(platformData.value))
    .enter().append('g')
    .attr('class', 'arc')

  arcs.append('path')
    .attr('d', arc)
    .attr('fill', d => d.data.color)
    .attr('opacity', d => d.data.visible ? 0.8 : 0.3)
    .on('click', (event, d) => {
      // 左键：筛选（隐藏/显示）
      if (event.button === 0) {
        filterPlatform(d.data.platform)
      }
    })
    .on('contextmenu', (event, d) => {
      // 右键：下钻（查看详情）
      event.preventDefault()
      drillDownPlatform(d.data.platform)
    })
    .on('mouseover', function(event, d) {
      d3.select(this).attr('opacity', 0.9)
    })
    .on('mouseout', function(event, d) {
      d3.select(this).attr('opacity', d.data.visible ? 0.8 : 0.3)
    })

  // 添加标签
  arcs.append('text')
    .attr('transform', d => `translate(${arc.centroid(d)})`)
    .attr('text-anchor', 'middle')
    .attr('font-size', '12px')
    .attr('fill', 'white')
    .text(d => d.data.visible && d.data.percentage > 3 ? `${d.data.percentage}%` : '')
}

// 绘制柱状图
const drawBarChart = () => {
  if (!chartContainer.value || platformData.value.length === 0) return

  // 清空容器
  d3.select(chartContainer.value).selectAll('*').remove()

  const margin = { top: 30, right: 40, bottom: 50, left: 80 }
  const containerRect = chartContainer.value.getBoundingClientRect()
  const width = Math.max(300, containerRect.width - margin.left - margin.right)
  const height = Math.max(180, containerRect.height - margin.top - margin.bottom - 80)

  const svg = d3.select(chartContainer.value)
    .append('svg')
    .attr('width', width + margin.left + margin.right)
    .attr('height', height + margin.top + margin.bottom)

  const g = svg.append('g')
    .attr('transform', `translate(${margin.left},${margin.top})`)

  const x = d3.scaleBand()
    .domain(platformData.value.map(d => d.platform))
    .range([0, width])
    .padding(0.1)

  const y = d3.scaleLinear()
    .domain([0, d3.max(platformData.value, d => d.count)])
    .range([height, 0])

  // 绘制柱状图
  g.selectAll('.bar')
    .data(platformData.value)
    .enter().append('rect')
    .attr('class', 'bar')
    .attr('x', d => x(d.platform))
    .attr('width', x.bandwidth())
    .attr('y', d => y(d.count))
    .attr('height', d => height - y(d.count))
    .attr('fill', d => d.color)
    .attr('opacity', 0.8)
    .on('click', (event, d) => {
      // 左键：筛选（隐藏/显示）
      if (event.button === 0) {
        filterPlatform(d.platform)
      }
    })
    .on('contextmenu', (event, d) => {
      // 右键：下钻（查看详情）
      event.preventDefault()
      drillDownPlatform(d.platform)
    })
    .on('mouseover', function(event, d) {
      d3.select(this).attr('opacity', 0.9)
    })
    .on('mouseout', function(event, d) {
      d3.select(this).attr('opacity', 0.8)
    })

  // 添加X轴
  g.append('g')
    .attr('transform', `translate(0,${height})`)
    .call(d3.axisBottom(x))
    .selectAll('text')
    .attr('transform', 'rotate(-45)')
    .style('text-anchor', 'end')

  // 添加Y轴
  g.append('g')
    .call(d3.axisLeft(y))

  // 添加数值标签
  g.selectAll('.bar-label')
    .data(platformData.value)
    .enter().append('text')
    .attr('class', 'bar-label')
    .attr('x', d => x(d.platform) + x.bandwidth() / 2)
    .attr('y', d => y(d.count) - 5)
    .attr('text-anchor', 'middle')
    .attr('font-size', '12px')
    .text(d => d.count)
}

// 绘制图表
const drawChart = () => {
  if (chartType.value === 'pie') {
    drawPieChart()
  } else {
    drawBarChart()
  }
}

// 监听数据变化
watch(() => props.data, () => {
  updatePlatformData()
  drawChart()
}, { deep: true })

watch(chartType, drawChart)

onMounted(() => {
  updatePlatformData()
  drawChart()
})
</script>

<style scoped>
.platform-chart {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  height: 100%;
  display: flex;
  flex-direction: column;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 6px;
  border: 1px solid #e4e7ed;
  flex-shrink: 0;
}

.chart-header h3 {
  margin: 0;
  font-size: 16px;
  color: #303133;
}

.chart-container {
  flex: 1;
  min-height: 300px;
}

.chart-legend {
  margin-top: 12px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 6px;
  max-height: 120px;
  overflow-y: auto;
}

.legend-tip {
  font-size: 11px;
  color: #909399;
  text-align: center;
  margin-bottom: 8px;
  padding: 4px 8px;
  background: #e6f7ff;
  border-radius: 4px;
  border: 1px solid #91d5ff;
}

.legend-items {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 8px;
}

.legend-item {
  display: flex;
  align-items: center;
  padding: 6px 8px;
  cursor: pointer;
  transition: all 0.2s;
  border-radius: 4px;
  background: white;
  border: 1px solid #e4e7ed;
}

.legend-item:hover {
  background-color: #e6f7ff;
  border-color: #91d5ff;
  transform: translateY(-1px);
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.legend-item.disabled {
  opacity: 0.5;
}

.legend-color {
  width: 14px;
  height: 14px;
  border-radius: 3px;
  margin-right: 8px;
  flex-shrink: 0;
}

.legend-label {
  flex: 1;
  font-size: 12px;
  color: #606266;
}

.legend-count {
  font-size: 12px;
  color: #909399;
  margin-left: 8px;
}

:deep(.arc:hover) {
  cursor: pointer;
}

:deep(.bar:hover) {
  cursor: pointer;
}
</style>

