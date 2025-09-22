<template>
  <div class="histogram-chart-container">
    <div ref="chartRef" class="histogram-chart"></div>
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

  const { bins, counts } = processData()
  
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
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      },
      formatter: (params: any) => {
        if (params && params.length > 0) {
          const data = params[0]
          return `
            <div>
              <strong>${data.name}</strong><br/>
              数量: ${data.value}<br/>
              占比: ${((data.value / counts.reduce((a: number, b: number) => a + b, 0)) * 100).toFixed(1)}%
            </div>
          `
        }
        return ''
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: bins,
      axisLabel: {
        rotate: 45,
        fontSize: 12
      },
      axisTick: {
        alignWithLabel: true
      }
    },
    yAxis: {
      type: 'value',
      name: '数量',
      axisLabel: {
        formatter: '{value}'
      },
      // 如果是处罚金额，使用对数刻度
      scale: props.title.includes('处罚金额')
    },
    series: [{
      name: '数量',
      type: 'bar',
      data: counts,
      itemStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: '#52c41a' },
            { offset: 1, color: '#389e0d' }
          ]
        }
      },
      emphasis: {
        itemStyle: {
          color: '#237804'
        }
      },
      barWidth: '80%'
    }]
  }

  chartInstance.setOption(option, true)
}

// 处理数据
const processData = () => {
  if (!props.data || !props.data.distribution) {
    return { bins: [], counts: [] }
  }

  const distribution = props.data.distribution
  const bins = Object.keys(distribution).sort((a, b) => {
    // 如果是数值，按数值排序
    const numA = parseFloat(a)
    const numB = parseFloat(b)
    if (!isNaN(numA) && !isNaN(numB)) {
      return numA - numB
    }
    // 否则按字符串排序
    return a.localeCompare(b)
  })
  const counts = bins.map(bin => distribution[bin] as number)

  return { bins, counts }
}

// 处理图表点击事件
const handleChartClick = (params: any) => {
  if (params.componentType === 'series') {
    console.log('直方图点击:', params.name, params.value)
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
.histogram-chart-container {
  width: 100%;
  height: 100%;
  position: relative;
}

.histogram-chart {
  width: 100%;
  height: 100%;
  min-height: 400px;
}
</style>
