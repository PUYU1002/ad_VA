<template>
  <div class="pie-chart-container">
    <div ref="chartRef" class="pie-chart"></div>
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

  const pieData = processData()
  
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
            数量: ${params.value}<br/>
            占比: ${params.percent}%
          </div>
        `
      }
    },
    legend: {
      orient: 'vertical',
      left: 'left',
      top: 'middle',
      textStyle: {
        fontSize: 12
      }
    },
    series: [{
      name: '数量',
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['60%', '50%'],
      data: pieData,
      emphasis: {
        itemStyle: {
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      },
      label: {
        show: true,
        formatter: '{b}: {c}'
      },
      labelLine: {
        show: true
      }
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
  const total = Object.values(distribution).reduce((sum: number, value: any) => sum + value, 0)
  
  // 如果是违规类型或广告模态，根据模式处理数据
  if ((props.title.includes('违规类型') || props.title.includes('广告模态')) && props.isSplitMode) {
    return processArrayData(distribution)
  }
  
  return Object.entries(distribution).map(([name, value]) => ({
    name,
    value,
    itemStyle: {
      color: getColorByIndex(Object.keys(distribution).indexOf(name))
    }
  }))
}

// 处理数组数据（通用方法）
const processArrayData = (distribution: any) => {
  const itemCounts: Record<string, number> = {}
  
  // 统计每个项目的出现次数
  Object.entries(distribution).forEach(([combination, count]) => {
    // 解析组合字符串，如 "['3.2-夸大陈述', '3.3-虚假诱导']"
    const items = combination.replace(/[\[\]']/g, '').split(', ').filter(t => t.trim())
    items.forEach(item => {
      itemCounts[item] = (itemCounts[item] || 0) + (count as number)
    })
  })
  
  // 按出现次数排序，取前10个
  const sortedItems = Object.entries(itemCounts)
    .sort(([,a], [,b]) => b - a)
    .slice(0, 10)
  
  return sortedItems.map(([name, value], index) => ({
    name,
    value,
    itemStyle: {
      color: getColorByIndex(index)
    }
  }))
}

// 获取颜色
const getColorByIndex = (index: number) => {
  const colors = [
    '#409eff', '#67c23a', '#e6a23c', '#f56c6c', '#909399',
    '#1890ff', '#52c41a', '#faad14', '#ff4d4f', '#8c8c8c',
    '#722ed1', '#13c2c2', '#eb2f96', '#fa8c16', '#a0d911'
  ]
  return colors[index % colors.length]
}

// 处理图表点击事件
const handleChartClick = (params: any) => {
  if (params.componentType === 'series') {
    console.log('饼图点击:', params.name, params.value)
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
.pie-chart-container {
  width: 100%;
  height: 100%;
  position: relative;
}

.pie-chart {
  width: 100%;
  height: 100%;
  min-height: 400px;
}
</style>
