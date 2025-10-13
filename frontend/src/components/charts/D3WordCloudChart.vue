<template>
  <div class="d3-wordcloud-container">
    <div ref="chartRef" class="d3-wordcloud-chart"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as d3 from 'd3'

// 定义props
interface Props {
  data: any
  title: string
  filters?: any[]
  isSplitMode?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  data: () => ({}),
  title: '',
  filters: () => [],
  isSplitMode: true
})

// 定义emits
const emit = defineEmits<{
  filterChange: [filterKey: string, value: any]
}>()

// 响应式数据
const chartRef = ref<HTMLElement>()
let svg: d3.Selection<SVGElement, unknown, null, undefined> | null = null

// 初始化图表
const initChart = () => {
  if (!chartRef.value) return

  // 清空之前的内容
  d3.select(chartRef.value).selectAll('*').remove()

  // 创建SVG
  const container = d3.select(chartRef.value)
  const width = chartRef.value.clientWidth || 800
  const height = chartRef.value.clientHeight || 400

  svg = container
    .append('svg')
    .attr('width', width)
    .attr('height', height)
    .style('background', '#f8f9fa')

  updateChart()
}

// 更新图表
const updateChart = () => {
  if (!svg || !props.data) return

  const data = processData()
  if (data.length === 0) return

  // 清空之前的内容
  svg.selectAll('*').remove()

  const width = parseInt(svg.attr('width'))
  const height = parseInt(svg.attr('height'))

  // 创建词云布局
  const words = data.map(d => ({
    text: d.name,
    size: Math.max(12, Math.min(60, d.value * 2))
  }))

  // 简单的词云布局算法
  const positions = layoutWords(words, width, height)

  // 绘制词云
  const g = svg.append('g')
    .attr('transform', `translate(${width/2}, ${height/2})`)

  g.selectAll('text')
    .data(positions)
    .enter()
    .append('text')
    .attr('x', d => d.x)
    .attr('y', d => d.y)
    .attr('text-anchor', 'middle')
    .attr('dominant-baseline', 'middle')
    .attr('font-size', d => d.size + 'px')
    .attr('font-weight', 'bold')
    .attr('fill', (d, i) => getColorByIndex(i))
    .attr('opacity', 0.8)
    .text(d => d.text)
    .on('mouseover', function(event, d) {
      d3.select(this)
        .attr('opacity', 1)
        .attr('font-size', (d.size + 5) + 'px')
        .style('cursor', 'pointer')
    })
    .on('mouseout', function(event, d) {
      d3.select(this)
        .attr('opacity', 0.8)
        .attr('font-size', d.size + 'px')
    })
    .on('click', function(event, d) {
      console.log('词云点击:', d.text, d.value)
      emit('filterChange', 'keyword', d.text)
    })

  // 添加标题
  svg.append('text')
    .attr('x', width / 2)
    .attr('y', 30)
    .attr('text-anchor', 'middle')
    .attr('font-size', '16px')
    .attr('font-weight', 'bold')
    .attr('fill', '#333')
    .text(props.title)
}

// 简单的词云布局算法
const layoutWords = (words: any[], width: number, height: number) => {
  const positions: any[] = []
  const maxAttempts = 50

  words.forEach((word, index) => {
    let placed = false
    let attempts = 0

    while (!placed && attempts < maxAttempts) {
      const x = (Math.random() - 0.5) * width * 0.8
      const y = (Math.random() - 0.5) * height * 0.8

      // 检查是否与已有词重叠
      const overlaps = positions.some(pos => {
        const dx = x - pos.x
        const dy = y - pos.y
        const distance = Math.sqrt(dx * dx + dy * dy)
        const minDistance = (word.size + pos.size) / 2 + 5
        return distance < minDistance
      })

      if (!overlaps) {
        positions.push({
          ...word,
          x,
          y
        })
        placed = true
      }

      attempts++
    }

    // 如果无法放置，强制放置
    if (!placed) {
      positions.push({
        ...word,
        x: (Math.random() - 0.5) * width * 0.8,
        y: (Math.random() - 0.5) * height * 0.8
      })
    }
  })

  return positions
}

// 处理数据
const processData = () => {
  if (!props.data || !props.data.distribution) {
    return []
  }

  const distribution = props.data.distribution
  
  // 如果是违规关键词，根据模式处理数据
  if (props.title.includes('违规关键词')) {
    if (props.isSplitMode) {
      return processArrayData(distribution)
    } else {
      return processCombinedData(distribution)
    }
  }
  
  return Object.entries(distribution)
    .map(([name, value]) => ({
      name,
      value: value as number
    }))
    .sort((a, b) => b.value - a.value)
    .slice(0, 30)
}

// 处理数组数据（拆分模式）
const processArrayData = (distribution: any) => {
  const keywordCounts: Record<string, number> = {}
  
  // 统计每个关键词的出现次数
  Object.entries(distribution).forEach(([combination, count]) => {
    const keywords = combination.replace(/[\[\]']/g, '').split(', ').filter(k => k.trim())
    keywords.forEach(keyword => {
      keywordCounts[keyword] = (keywordCounts[keyword] || 0) + (count as number)
    })
  })
  
  // 按出现次数排序，取前20个
  const sortedKeywords = Object.entries(keywordCounts)
    .sort(([,a], [,b]) => b - a)
    .slice(0, 20)
  
  return sortedKeywords.map(([name, value]) => ({
    name,
    value: value as number
  }))
}

// 处理组合数据
const processCombinedData = (distribution: any) => {
  return Object.entries(distribution)
    .map(([combination, value]) => ({
      name: combination.replace(/[\[\]']/g, '').replace(/,/g, ' + '),
      value: value as number
    }))
    .sort((a, b) => b.value - a.value)
    .slice(0, 15)
}

// 获取颜色
const getColorByIndex = (index: number) => {
  const colors = [
    '#409eff', '#67c23a', '#e6a23c', '#f56c6c', '#909399',
    '#1890ff', '#52c41a', '#faad14', '#ff4d4f', '#722ed1',
    '#13c2c2', '#eb2f96', '#fa8c16', '#a0d911', '#f5222d'
  ]
  return colors[index % colors.length]
}

// 处理窗口大小变化
const handleResize = () => {
  if (svg) {
    const container = d3.select(chartRef.value)
    const width = chartRef.value?.clientWidth || 800
    const height = chartRef.value?.clientHeight || 400
    
    svg.attr('width', width).attr('height', height)
    updateChart()
  }
}

// 监听props变化
watch(() => props.data, updateChart, { deep: true })
watch(() => props.isSplitMode, updateChart)

// 组件挂载
onMounted(() => {
  nextTick(() => {
    initChart()
  })
  window.addEventListener('resize', handleResize)
})

// 组件卸载
onUnmounted(() => {
  if (svg) {
    svg.remove()
    svg = null
  }
  window.removeEventListener('resize', handleResize)
})

// 暴露方法给父组件
defineExpose({
  resize: handleResize,
  updateData: updateChart
})
</script>

<style scoped>
.d3-wordcloud-container {
  width: 100%;
  height: 100%;
  position: relative;
}

.d3-wordcloud-chart {
  width: 100%;
  height: 100%;
  min-height: 400px;
}
</style>


