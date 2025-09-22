<template>
  <div class="violation-chart">
    <div class="chart-header">
      <h3>违规类型分析</h3>
      <div class="chart-controls">
        <el-radio-group v-model="chartType" size="small">
          <el-radio-button label="treemap">矩形树图</el-radio-button>
          <el-radio-button label="sunburst">旭日图</el-radio-button>
        </el-radio-group>
      </div>
    </div>
    <div ref="chartContainer" class="chart-container"></div>
    <div class="chart-summary">
      <div class="summary-item">
        <span class="label">违规类型数:</span>
        <span class="value">{{ violationData.length }}</span>
      </div>
      <div class="summary-item">
        <span class="label">最高频类型:</span>
        <span class="value">{{ topViolationType }}</span>
      </div>
      <div class="summary-item">
        <span class="label">占比:</span>
        <span class="value">{{ topViolationPercentage }}%</span>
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

const emit = defineEmits(['violationFilter', 'violationDrillDown'])

const chartContainer = ref(null)
const chartType = ref('treemap')

// 计算违规类型数据
const violationData = ref([])

// 颜色方案 - 现代化配色
const colorScheme = d3.scaleOrdinal()
  .domain(['医疗用语', '疾病预防治疗功能', '功效', '安全性', '断言', '保证', '其他'])
  .range(['#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc', '#5d7092'])

// 更新违规类型数据
const updateViolationData = () => {
  const violationCounts = {}
  props.data.forEach(item => {
    const violations = item.violation_keywords || []
    violations.forEach(violation => {
      violationCounts[violation] = (violationCounts[violation] || 0) + 1
    })
  })

  violationData.value = Object.entries(violationCounts)
    .map(([violation, count]) => ({
      violation,
      count,
      percentage: (count / props.data.length * 100).toFixed(1),
      color: colorScheme(violation),
      visible: true
    }))
    .sort((a, b) => b.count - a.count)
}

// 计算统计信息
const topViolationType = computed(() => {
  return violationData.value.length > 0 ? violationData.value[0].violation : '-'
})

const topViolationPercentage = computed(() => {
  return violationData.value.length > 0 ? violationData.value[0].percentage : '0'
})

// 筛选违规类型（隐藏/显示）
const filterViolation = (violation) => {
  const item = violationData.value.find(v => v.violation === violation)
  if (item) {
    item.visible = !item.visible
    drawChart()
    emit('violationFilter', { violation, visible: item.visible })
  }
}

// 下钻违规类型（查看详情）
const drillDownViolation = (violation) => {
  emit('violationDrillDown', { violation })
}

// 绘制矩形树图
const drawTreemap = () => {
  if (!chartContainer.value || violationData.value.length === 0) return

  d3.select(chartContainer.value).selectAll('*').remove()

  const containerRect = chartContainer.value.getBoundingClientRect()
  const width = Math.max(300, containerRect.width - 20)
  const height = Math.max(200, containerRect.height - 80)
  const margin = 10

  const svg = d3.select(chartContainer.value)
    .append('svg')
    .attr('width', width)
    .attr('height', height)

  const treemap = d3.treemap()
    .size([width - 2 * margin, height - 2 * margin])
    .padding(2)

  const root = d3.hierarchy({ children: violationData.value })
    .sum(d => d.count)

  treemap(root)

  const g = svg.append('g')
    .attr('transform', `translate(${margin}, ${margin})`)

  const cells = g.selectAll('.cell')
    .data(root.leaves())
    .enter().append('g')
    .attr('class', 'cell')
    .attr('transform', d => `translate(${d.x0},${d.y0})`)

  cells.append('rect')
    .attr('width', d => d.x1 - d.x0)
    .attr('height', d => d.y1 - d.y0)
    .attr('fill', d => d.data.color)
    .attr('opacity', d => d.data.visible ? 0.8 : 0.3)
    .on('click', (event, d) => {
      // 左键：筛选（隐藏/显示）
      if (event.button === 0) {
        filterViolation(d.data.violation)
      }
    })
    .on('contextmenu', (event, d) => {
      // 右键：下钻（查看详情）
      event.preventDefault()
      drillDownViolation(d.data.violation)
    })
    .on('mouseover', function(event, d) {
      d3.select(this).attr('opacity', 0.9)
    })
    .on('mouseout', function(event, d) {
      d3.select(this).attr('opacity', d.data.visible ? 0.8 : 0.3)
    })

  cells.append('text')
    .attr('x', d => (d.x1 - d.x0) / 2)
    .attr('y', d => (d.y1 - d.y0) / 2)
    .attr('text-anchor', 'middle')
    .attr('dominant-baseline', 'middle')
    .attr('font-size', d => Math.min(12, (d.x1 - d.x0) / 8))
    .attr('fill', 'white')
    .text(d => d.data.count > 5 ? d.data.violation : '')
    .style('pointer-events', 'none')
}

// 绘制旭日图
const drawSunburst = () => {
  if (!chartContainer.value || violationData.value.length === 0) return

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

  const partition = d3.partition()
    .size([2 * Math.PI, radius])

  const root = d3.hierarchy({ children: violationData.value })
    .sum(d => d.count)

  partition(root)

  const arc = d3.arc()
    .startAngle(d => d.x0)
    .endAngle(d => d.x1)
    .innerRadius(d => d.y0)
    .outerRadius(d => d.y1)

  const arcs = g.selectAll('.arc')
    .data(root.descendants().filter(d => d.depth === 1))
    .enter().append('g')
    .attr('class', 'arc')

  arcs.append('path')
    .attr('d', arc)
    .attr('fill', d => d.data.color)
    .attr('opacity', d => d.data.visible ? 0.8 : 0.3)
    .on('click', (event, d) => {
      // 左键：筛选（隐藏/显示）
      if (event.button === 0) {
        filterViolation(d.data.violation)
      }
    })
    .on('contextmenu', (event, d) => {
      // 右键：下钻（查看详情）
      event.preventDefault()
      drillDownViolation(d.data.violation)
    })
    .on('mouseover', function(event, d) {
      d3.select(this).attr('opacity', 0.9)
    })
    .on('mouseout', function(event, d) {
      d3.select(this).attr('opacity', d.data.visible ? 0.8 : 0.3)
    })

  arcs.append('text')
    .attr('transform', d => {
      const x = (d.x0 + d.x1) / 2 * 180 / Math.PI
      const y = (d.y0 + d.y1) / 2
      return `rotate(${x - 90}) translate(${y},0)`
    })
    .attr('text-anchor', 'middle')
    .attr('font-size', '12px')
    .attr('fill', 'white')
    .text(d => d.data.count > 3 ? d.data.violation : '')
    .style('pointer-events', 'none')
}

// 绘制图表
const drawChart = () => {
  if (chartType.value === 'treemap') {
    drawTreemap()
  } else {
    drawSunburst()
  }
}

// 监听数据变化
watch(() => props.data, () => {
  updateViolationData()
  drawChart()
}, { deep: true })

watch(chartType, drawChart)

onMounted(() => {
  updateViolationData()
  drawChart()
})
</script>

<style scoped>
.violation-chart {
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

.chart-summary {
  display: flex;
  justify-content: space-around;
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #e4e7ed;
}

.summary-item {
  text-align: center;
}

.summary-item .label {
  display: block;
  font-size: 12px;
  color: #909399;
  margin-bottom: 5px;
}

.summary-item .value {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}

:deep(.cell:hover) {
  cursor: pointer;
}

:deep(.arc:hover) {
  cursor: pointer;
}
</style>

