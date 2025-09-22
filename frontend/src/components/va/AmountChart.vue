<template>
  <div class="amount-chart">
    <div class="chart-header">
      <h3>处罚金额分布</h3>
      <div class="chart-controls">
        <el-radio-group v-model="chartType" size="small">
          <el-radio-button label="histogram">直方图</el-radio-button>
          <el-radio-button label="boxplot">箱线图</el-radio-button>
        </el-radio-group>
      </div>
    </div>
    <div ref="chartContainer" class="chart-container"></div>
    <div class="chart-summary">
      <div class="summary-item">
        <span class="label">平均金额:</span>
        <span class="value">{{ formatAmount(avgAmount) }}</span>
      </div>
      <div class="summary-item">
        <span class="label">中位数:</span>
        <span class="value">{{ formatAmount(medianAmount) }}</span>
      </div>
      <div class="summary-item">
        <span class="label">最大金额:</span>
        <span class="value">{{ formatAmount(maxAmount) }}</span>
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

const chartContainer = ref(null)
const chartType = ref('histogram')

// 计算统计数据
const amounts = computed(() => {
  return props.data
    .map(d => d.punishment_amount_yuan || 0)
    .filter(amount => amount > 0)
    .sort((a, b) => a - b)
})

const avgAmount = computed(() => {
  if (amounts.value.length === 0) return 0
  return amounts.value.reduce((sum, amount) => sum + amount, 0) / amounts.value.length
})

const medianAmount = computed(() => {
  if (amounts.value.length === 0) return 0
  const sorted = [...amounts.value].sort((a, b) => a - b)
  const mid = Math.floor(sorted.length / 2)
  return sorted.length % 2 === 0 
    ? (sorted[mid - 1] + sorted[mid]) / 2 
    : sorted[mid]
})

const maxAmount = computed(() => {
  return amounts.value.length > 0 ? Math.max(...amounts.value) : 0
})

// 格式化金额
const formatAmount = (amount) => {
  if (!amount) return '¥0'
  return new Intl.NumberFormat('zh-CN', {
    style: 'currency',
    currency: 'CNY',
    minimumFractionDigits: 0
  }).format(amount)
}

// 绘制直方图
const drawHistogram = () => {
  if (!chartContainer.value || amounts.value.length === 0) return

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

  // 创建直方图
  const histogram = d3.histogram()
    .value(d => d)
    .domain([0, maxAmount.value])
    .thresholds(20)

  const bins = histogram(amounts.value)

  const x = d3.scaleLinear()
    .domain([0, maxAmount.value])
    .range([0, width])

  const y = d3.scaleLinear()
    .domain([0, d3.max(bins, d => d.length)])
    .range([height, 0])

  // 绘制柱状图
  g.selectAll('.bar')
    .data(bins)
    .enter().append('rect')
    .attr('class', 'bar')
    .attr('x', d => x(d.x0))
    .attr('width', d => x(d.x1) - x(d.x0) - 1)
    .attr('y', d => y(d.length))
    .attr('height', d => height - y(d.length))
    .attr('fill', '#5470c6')
    .attr('opacity', 0.7)

  // 添加X轴
  g.append('g')
    .attr('transform', `translate(0,${height})`)
    .call(d3.axisBottom(x).tickFormat(d => formatAmount(d).replace('¥', '')))

  // 添加Y轴
  g.append('g')
    .call(d3.axisLeft(y))

  // 添加标签
  g.append('text')
    .attr('transform', 'rotate(-90)')
    .attr('y', 0 - margin.left)
    .attr('x', 0 - (height / 2))
    .attr('dy', '1em')
    .style('text-anchor', 'middle')
    .text('案例数量')

  g.append('text')
    .attr('transform', `translate(${width / 2}, ${height + margin.bottom - 5})`)
    .style('text-anchor', 'middle')
    .text('处罚金额')
}

// 绘制箱线图
const drawBoxplot = () => {
  if (!chartContainer.value || amounts.value.length === 0) return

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

  // 计算箱线图数据
  const sorted = [...amounts.value].sort((a, b) => a - b)
  const q1 = d3.quantile(sorted, 0.25)
  const median = d3.quantile(sorted, 0.5)
  const q3 = d3.quantile(sorted, 0.75)
  const iqr = q3 - q1
  const min = Math.max(sorted[0], q1 - 1.5 * iqr)
  const max = Math.min(sorted[sorted.length - 1], q3 + 1.5 * iqr)

  const y = d3.scaleLinear()
    .domain([min, max])
    .range([height, 0])

  const x = d3.scaleBand()
    .domain(['金额分布'])
    .range([0, width])
    .padding(0.5)

  // 绘制箱体
  g.append('rect')
    .attr('x', x('金额分布'))
    .attr('y', y(q3))
    .attr('width', x.bandwidth())
    .attr('height', y(q1) - y(q3))
    .attr('fill', '#5470c6')
    .attr('opacity', 0.3)
    .attr('stroke', '#409eff')
    .attr('stroke-width', 2)

  // 绘制中位数线
  g.append('line')
    .attr('x1', x('金额分布'))
    .attr('x2', x('金额分布') + x.bandwidth())
    .attr('y1', y(median))
    .attr('y2', y(median))
    .attr('stroke', '#409eff')
    .attr('stroke-width', 3)

  // 绘制须线
  g.append('line')
    .attr('x1', x('金额分布') + x.bandwidth() / 2)
    .attr('x2', x('金额分布') + x.bandwidth() / 2)
    .attr('y1', y(q3))
    .attr('y2', y(max))
    .attr('stroke', '#409eff')
    .attr('stroke-width', 2)

  g.append('line')
    .attr('x1', x('金额分布') + x.bandwidth() / 2)
    .attr('x2', x('金额分布') + x.bandwidth() / 2)
    .attr('y1', y(q1))
    .attr('y2', y(min))
    .attr('stroke', '#409eff')
    .attr('stroke-width', 2)

  // 添加Y轴
  g.append('g')
    .call(d3.axisLeft(y).tickFormat(d => formatAmount(d).replace('¥', '')))

  // 添加X轴
  g.append('g')
    .attr('transform', `translate(0,${height})`)
    .call(d3.axisBottom(x))
}

// 绘制图表
const drawChart = () => {
  if (chartType.value === 'histogram') {
    drawHistogram()
  } else {
    drawBoxplot()
  }
}

// 监听数据变化
watch(() => props.data, drawChart, { deep: true })
watch(chartType, drawChart)

onMounted(() => {
  drawChart()
})
</script>

<style scoped>
.amount-chart {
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
  min-height: 200px;
  width: 100%;
  overflow: hidden;
}

.chart-summary {
  display: flex;
  justify-content: space-around;
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid #e4e7ed;
  flex-shrink: 0;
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

:deep(.bar:hover) {
  opacity: 0.8;
  cursor: pointer;
}
</style>
