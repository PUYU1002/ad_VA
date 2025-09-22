<template>
  <div class="scatter-chart-container">
    <div ref="chartRef" class="scatter-chart"></div>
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
  updateChart()
  
  // 添加点击事件监听
  chartInstance.on('click', handleChartClick)
  
  // 监听窗口大小变化
  window.addEventListener('resize', handleResize)
}

// 更新图表
const updateChart = () => {
  if (!chartInstance || !props.data) return

  const scatterData = processData()
  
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
            <strong>${params.data[3] || '数据点'}</strong><br/>
            X: ${params.data[0]}<br/>
            Y: ${params.data[1]}<br/>
            值: ${params.data[2]}
          </div>
        `
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      name: props.data.xAxisName || 'X轴',
      nameLocation: 'middle',
      nameGap: 30,
      axisLabel: {
        formatter: '{value}'
      }
    },
    yAxis: {
      type: 'value',
      name: props.data.yAxisName || 'Y轴',
      nameLocation: 'middle',
      nameGap: 50,
      axisLabel: {
        formatter: '{value}'
      }
    },
    series: [{
      type: 'scatter',
      data: scatterData,
      symbolSize: (data: any) => {
        // 根据数值大小调整点的大小
        return Math.max(8, Math.min(30, data[2] * 2))
      },
      itemStyle: {
        color: (params: any) => {
          // 根据数值大小调整颜色
          const value = params.data[2]
          const maxValue = Math.max(...scatterData.map((d: any) => d[2]))
          const ratio = value / maxValue
          return `hsl(${240 - ratio * 120}, 70%, 50%)`
        },
        opacity: 0.7
      },
      emphasis: {
        itemStyle: {
          opacity: 1,
          borderColor: '#333',
          borderWidth: 2
        }
      }
    }]
  }

  chartInstance.setOption(option, true)
}

// 处理数据
const processData = () => {
  if (!props.data || !props.data.scatter_data) {
    return []
  }

  const scatterData = props.data.scatter_data
  
  // 转换数据格式为 [x, y, value, name] 格式
  return scatterData.map((item: any) => [
    item.x,
    item.y,
    item.value,
    item.name || `${item.x}, ${item.y}`
  ])
}

// 处理图表点击事件
const handleChartClick = (params: any) => {
  console.log('散点图点击:', params.data)
  emit('filterChange', 'point', params.data)
}

// 处理窗口大小变化
const handleResize = () => {
  if (chartInstance) {
    chartInstance.resize()
  }
}

// 监听props变化
watch(() => props.data, updateChart, { deep: true })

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
  updateData: updateChart
})
</script>

<style scoped>
.scatter-chart-container {
  width: 100%;
  height: 100%;
  position: relative;
}

.scatter-chart {
  width: 100%;
  height: 100%;
  min-height: 400px;
}
</style>
