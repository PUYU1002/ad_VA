<template>
  <div class="wordcloud-chart-container">
    <div ref="chartRef" class="wordcloud-chart"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'

// 定义props
interface Props {
  data: any
  title: string
  filters?: any[]
}

const props = withDefaults(defineProps<Props>(), {
  data: () => ({}),
  title: '',
  filters: () => []
})

// 定义emits
const emit = defineEmits<{
  filterChange: [filterKey: string, value: any]
}>()

// 响应式数据
const chartRef = ref<HTMLElement>()
let chartInstance: echarts.ECharts | null = null

// 初始化图表
const initChart = () => {
  if (!chartRef.value) return

  chartInstance = echarts.init(chartRef.value)
  updateChartOption()
  
  // 添加点击事件监听
  chartInstance.on('click', handleChartClick)
  
  // 监听窗口大小变化
  window.addEventListener('resize', handleResize)
}

// 更新图表配置
const updateChartOption = () => {
  if (!chartInstance || !props.data) return

  const wordData = processData()
  
  const option = {
    title: {
      text: props.title,
      left: 'center',
      top: 20,
      textStyle: {
        fontSize: 16,
        color: '#333'
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        return `
          <div>
            <strong>${params.name}</strong><br/>
            出现次数: ${params.value}
          </div>
        `
      }
    },
    series: [{
      type: 'wordCloud',
      gridSize: 2,
      sizeRange: [12, 50],
      rotationRange: [-90, 90],
      shape: 'pentagon',
      width: '100%',
      height: '100%',
      textStyle: {
        fontFamily: 'sans-serif',
        fontWeight: 'normal',
        color: () => {
          const colors = ['#409eff', '#67c23a', '#e6a23c', '#f56c6c', '#909399', '#1890ff', '#52c41a', '#faad14', '#ff4d4f']
          return colors[Math.floor(Math.random() * colors.length)]
        }
      },
      emphasis: {
        focus: 'self',
        textStyle: {
          textShadowBlur: 10,
          textShadowColor: '#333'
        }
      },
      data: wordData
    }]
  }

  chartInstance.setOption(option, true)
}

// 处理数据
const processData = () => {
  if (!props.data || !props.data.distribution) {
    return []
  }

  const distribution = props.data.distribution
  
  // 如果是违规关键词，需要处理数组格式的数据
  if (props.title.includes('违规关键词')) {
    return processViolationKeywordsData(distribution)
  }
  
  return Object.entries(distribution)
    .map(([name, value]) => ({
      name,
      value: value as number
    }))
    .sort((a, b) => b.value - a.value)
    .slice(0, 50) // 只显示前50个词
}

// 处理违规关键词数据（数组格式）
const processViolationKeywordsData = (distribution: any) => {
  const keywordCounts: Record<string, number> = {}
  
  // 统计每个关键词的出现次数
  Object.entries(distribution).forEach(([combination, count]) => {
    // 解析组合字符串，如 "['100%安全有效', '效果可见有证可循']"
    const keywords = combination.replace(/[\[\]']/g, '').split(', ').filter(k => k.trim())
    keywords.forEach(keyword => {
      keywordCounts[keyword] = (keywordCounts[keyword] || 0) + (count as number)
    })
  })
  
  // 按出现次数排序，取前30个
  const sortedKeywords = Object.entries(keywordCounts)
    .sort(([,a], [,b]) => b - a)
    .slice(0, 30)
  
  return sortedKeywords.map(([name, value]) => ({
    name,
    value: value as number
  }))
}

// 处理图表点击事件
const handleChartClick = (params: any) => {
  if (params.componentType === 'series') {
    console.log('词云图点击:', params.name, params.value)
    // 可以在这里触发筛选或其他交互
  }
}

// 处理窗口大小变化
const handleResize = () => {
  if (chartInstance) {
    chartInstance.resize()
  }
}

// 监听props变化
watch(() => props.data, updateChartOption, { deep: true })

// 组件挂载
onMounted(() => {
  nextTick(() => {
    initChart()
  })
})

// 组件卸载
onUnmounted(() => {
  if (chartInstance) {
    chartInstance.dispose()
    chartInstance = null
  }
  window.removeEventListener('resize', handleResize)
})

// 暴露方法给父组件
defineExpose({
  resize: handleResize,
  updateData: updateChartOption
})
</script>

<style scoped>
.wordcloud-chart-container {
  width: 100%;
  height: 100%;
  position: relative;
}

.wordcloud-chart {
  width: 100%;
  height: 100%;
  min-height: 400px;
}
</style>
