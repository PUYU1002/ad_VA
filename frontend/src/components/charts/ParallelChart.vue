<template>
  <div class="parallel-chart-container">
    <div ref="chartRef" class="parallel-chart"></div>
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

  const { dimensions, data } = processData()
  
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
        const data = params.data
        let tooltip = '<div>'
        dimensions.forEach((dim: any, index: number) => {
          tooltip += `<strong>${dim.name}:</strong> ${data[index]}<br/>`
        })
        tooltip += '</div>'
        return tooltip
      }
    },
    parallelAxis: dimensions.map((dim: any) => ({
      dim: dimensions.indexOf(dim),
      name: dim.name,
      type: dim.type || 'value',
      nameLocation: 'end',
      nameGap: 20,
      nameTextStyle: {
        fontSize: 12
      }
    })),
    series: [{
      type: 'parallel',
      data: data,
      lineStyle: {
        width: 1,
        opacity: 0.3
      },
      emphasis: {
        lineStyle: {
          width: 3,
          opacity: 1
        }
      }
    }]
  }

  chartInstance.setOption(option, true)
}

// 处理数据
const processData = () => {
  if (!props.data || !props.data.parallelData) {
    return { dimensions: [], data: [] }
  }

  const parallelData = props.data.parallelData
  const dimensions = parallelData.dimensions || []
  const data = parallelData.data || []

  return { dimensions, data }
}

// 处理图表点击事件
const handleChartClick = (params: any) => {
  console.log('平行坐标图点击:', params.data)
  emit('filterChange', 'line', params.data)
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
.parallel-chart-container {
  width: 100%;
  height: 100%;
  position: relative;
}

.parallel-chart {
  width: 100%;
  height: 100%;
  min-height: 400px;
}
</style>


