<template>
  <div class="category-flow">
    <div class="chart-header">
      <h3>产品品类流向分析</h3>
      <div class="chart-controls">
        <el-radio-group v-model="chartType" size="small">
          <el-radio-button label="sankey">桑基图</el-radio-button>
          <el-radio-button label="chord">弦图</el-radio-button>
        </el-radio-group>
      </div>
    </div>
    <div ref="chartContainer" class="chart-container"></div>
    <div class="chart-legend">
      <div class="legend-title">品类分布</div>
      <div class="legend-items">
        <div 
          v-for="(item, index) in categoryData" 
          :key="item.category"
          class="legend-item"
          @click="toggleCategory(item.category)"
          :class="{ disabled: !item.visible }"
        >
          <div 
            class="legend-color" 
            :style="{ backgroundColor: item.color }"
          ></div>
          <span class="legend-label">{{ item.category }}</span>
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

const emit = defineEmits(['categoryClick'])

const chartContainer = ref(null)
const chartType = ref('sankey')

// 计算品类数据
const categoryData = ref([])
const flowData = ref([])

// 颜色方案 - 现代化配色
const colorScheme = d3.scaleOrdinal([
  '#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de',
  '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc', '#5d7092'
])

// 更新品类数据
const updateCategoryData = () => {
  const categoryCounts = {}
  const modalityCounts = {}
  const categoryModalityFlows = {}

  props.data.forEach(item => {
    const category = item.product_category || '未知品类'
    const modalities = item.modality_array || []
    
    categoryCounts[category] = (categoryCounts[category] || 0) + 1
    
    modalities.forEach(modality => {
      modalityCounts[modality] = (modalityCounts[modality] || 0) + 1
      
      const flowKey = `${category} -> ${modality}`
      categoryModalityFlows[flowKey] = (categoryModalityFlows[flowKey] || 0) + 1
    })
  })

  // 品类数据
  categoryData.value = Object.entries(categoryCounts)
    .map(([category, count], index) => ({
      category,
      count,
      percentage: (count / props.data.length * 100).toFixed(1),
      color: colorScheme(category),
      visible: true
    }))
    .sort((a, b) => b.count - a.count)

  // 流向数据
  flowData.value = Object.entries(categoryModalityFlows)
    .map(([flow, count]) => {
      const [source, target] = flow.split(' -> ')
      return { source, target, count }
    })
    .filter(d => d.count > 0)
}

// 切换品类显示
const toggleCategory = (category) => {
  const item = categoryData.value.find(c => c.category === category)
  if (item) {
    item.visible = !item.visible
    drawChart()
    emit('categoryClick', category, item.visible)
  }
}

// 绘制桑基图
const drawSankey = () => {
  if (!chartContainer.value || categoryData.value.length === 0) return

  d3.select(chartContainer.value).selectAll('*').remove()

  const containerRect = chartContainer.value.getBoundingClientRect()
  const width = Math.max(350, containerRect.width - 40)
  const height = Math.max(220, containerRect.height - 80)
  const margin = 20

  const svg = d3.select(chartContainer.value)
    .append('svg')
    .attr('width', width)
    .attr('height', height)

  const g = svg.append('g')
    .attr('transform', `translate(${margin}, ${margin})`)

  // 创建桑基图数据
  const nodes = []
  const links = []

  // 添加品类节点
  categoryData.value.forEach(item => {
    if (item.visible) {
      nodes.push({
        id: item.category,
        type: 'category',
        count: item.count,
        color: item.color
      })
    }
  })

  // 添加模态节点
  const modalities = [...new Set(flowData.value.map(d => d.target))]
  modalities.forEach(modality => {
    const count = flowData.value
      .filter(d => d.target === modality)
      .reduce((sum, d) => sum + d.count, 0)
    
    nodes.push({
      id: modality,
      type: 'modality',
      count,
      color: '#909399'
    })
  })

  // 添加连接
  flowData.value.forEach(d => {
    const sourceNode = nodes.find(n => n.id === d.source && n.type === 'category')
    const targetNode = nodes.find(n => n.id === d.target && n.type === 'modality')
    
    if (sourceNode && targetNode) {
      links.push({
        source: sourceNode.id,
        target: targetNode.id,
        value: d.count
      })
    }
  })

  // 绘制节点
  const nodeGroups = g.selectAll('.node')
    .data(nodes)
    .enter().append('g')
    .attr('class', 'node')
    .attr('transform', (d, i) => {
      const x = d.type === 'category' ? 0 : width - 2 * margin - 100
      const y = (i % Math.ceil(nodes.length / 2)) * 40 + 20
      return `translate(${x}, ${y})`
    })

  nodeGroups.append('rect')
    .attr('width', 100)
    .attr('height', 30)
    .attr('fill', d => d.color)
    .attr('opacity', 0.8)
    .on('click', (event, d) => {
      if (d.type === 'category') {
        toggleCategory(d.id)
      }
    })

  nodeGroups.append('text')
    .attr('x', 50)
    .attr('y', 20)
    .attr('text-anchor', 'middle')
    .attr('dominant-baseline', 'middle')
    .attr('font-size', '12px')
    .attr('fill', 'white')
    .text(d => d.id.length > 8 ? d.id.substring(0, 8) + '...' : d.id)

  // 绘制连接线
  const linkGroups = g.selectAll('.link')
    .data(links)
    .enter().append('g')
    .attr('class', 'link')

  linkGroups.append('path')
    .attr('d', d => {
      const sourceNode = nodes.find(n => n.id === d.source)
      const targetNode = nodes.find(n => n.id === d.target)
      if (!sourceNode || !targetNode) return ''

      const sourceX = sourceNode.type === 'category' ? 100 : width - 2 * margin - 100
      const targetX = targetNode.type === 'category' ? 0 : width - 2 * margin - 100
      const sourceY = (nodes.indexOf(sourceNode) % Math.ceil(nodes.length / 2)) * 40 + 35
      const targetY = (nodes.indexOf(targetNode) % Math.ceil(nodes.length / 2)) * 40 + 35

      return `M ${sourceX} ${sourceY} Q ${(sourceX + targetX) / 2} ${(sourceY + targetY) / 2 - 20} ${targetX} ${targetY}`
    })
    .attr('stroke', '#409eff')
    .attr('stroke-width', d => Math.max(1, d.value / 10))
    .attr('fill', 'none')
    .attr('opacity', 0.6)
}

// 绘制弦图
const drawChord = () => {
  if (!chartContainer.value || categoryData.value.length === 0) return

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

  // 创建矩阵数据
  const categories = categoryData.value.filter(d => d.visible).map(d => d.category)
  const modalities = [...new Set(flowData.value.map(d => d.target))]
  
  const matrix = categories.map(category => 
    modalities.map(modality => {
      const flow = flowData.value.find(d => d.source === category && d.target === modality)
      return flow ? flow.count : 0
    })
  )

  const chord = d3.chord()
    .padAngle(0.05)
    .sortSubgroups(d3.descending)

  const chords = chord(matrix)

  const arc = d3.arc()
    .innerRadius(radius - 20)
    .outerRadius(radius)

  const ribbon = d3.ribbon()
    .radius(radius - 20)

  // 绘制弧
  g.selectAll('.arc')
    .data(chords.groups)
    .enter().append('path')
    .attr('class', 'arc')
    .attr('d', arc)
    .attr('fill', (d, i) => colorScheme(categories[i]))
    .attr('opacity', 0.8)
    .on('click', (event, d) => {
      toggleCategory(categories[d.index])
    })

  // 绘制连接
  g.selectAll('.ribbon')
    .data(chords)
    .enter().append('path')
    .attr('class', 'ribbon')
    .attr('d', ribbon)
    .attr('fill', d => colorScheme(categories[d.source.index]))
    .attr('opacity', 0.6)

  // 添加标签
  g.selectAll('.arc-label')
    .data(chords.groups)
    .enter().append('text')
    .attr('class', 'arc-label')
    .attr('transform', d => {
      const angle = (d.startAngle + d.endAngle) / 2
      const x = Math.cos(angle - Math.PI / 2) * (radius - 10)
      const y = Math.sin(angle - Math.PI / 2) * (radius - 10)
      return `translate(${x}, ${y})`
    })
    .attr('text-anchor', d => {
      const angle = (d.startAngle + d.endAngle) / 2
      return angle > Math.PI ? 'end' : 'start'
    })
    .attr('font-size', '10px')
    .attr('fill', 'white')
    .text((d, i) => categories[i].length > 6 ? categories[i].substring(0, 6) + '...' : categories[i])
}

// 绘制图表
const drawChart = () => {
  if (chartType.value === 'sankey') {
    drawSankey()
  } else {
    drawChord()
  }
}

// 监听数据变化
watch(() => props.data, () => {
  updateCategoryData()
  drawChart()
}, { deep: true })

watch(chartType, drawChart)

onMounted(() => {
  updateCategoryData()
  drawChart()
})
</script>

<style scoped>
.category-flow {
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
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #e4e7ed;
}

.legend-title {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 10px;
}

.legend-items {
  max-height: 100px;
  overflow-y: auto;
}

.legend-item {
  display: flex;
  align-items: center;
  padding: 4px 0;
  cursor: pointer;
  transition: opacity 0.2s;
}

.legend-item:hover {
  background-color: #f5f7fa;
  border-radius: 4px;
  padding: 4px 8px;
  margin: 0 -8px;
}

.legend-item.disabled {
  opacity: 0.5;
}

.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 2px;
  margin-right: 8px;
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

:deep(.node:hover) {
  cursor: pointer;
}

:deep(.arc:hover) {
  cursor: pointer;
}
</style>
