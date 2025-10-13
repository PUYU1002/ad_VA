<template>
  <div class="boxplot-chart-container">
    <div ref="chartRef" class="boxplot-chart"></div>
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

  const { categories, boxplotData } = processData()
  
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
        return `
          <div>
            <strong>${params.name}</strong><br/>
            最小值: ${data[0]}<br/>
            Q1: ${data[1]}<br/>
            中位数: ${data[2]}<br/>
            Q3: ${data[3]}<br/>
            最大值: ${data[4]}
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
      type: 'category',
      data: categories,
      axisLabel: {
        rotate: 45,
        fontSize: 12
      }
    },
    yAxis: {
      type: 'value',
      name: props.data.yAxisName || '数值',
      nameLocation: 'middle',
      nameGap: 50,
      axisLabel: {
        formatter: '{value}'
      }
    },
    series: [{
      type: 'boxplot',
      data: boxplotData,
      itemStyle: {
        color: '#409eff',
        borderColor: '#1890ff'
      },
      emphasis: {
        itemStyle: {
          color: '#66b1ff',
          borderColor: '#409eff'
        }
      }
    }]
  }

  chartInstance.setOption(option, true)
}

// 处理数据
const processData = () => {
  if (!props.data || !props.data.boxplotData) {
    return { categories: [], boxplotData: [] }
  }

  const boxplotData = props.data.boxplotData
  const categories = Object.keys(boxplotData)
  const data = Object.values(boxplotData) as number[][]

  return { categories, boxplotData: data }
}

// 处理图表点击事件
const handleChartClick = (params: any) => {
  console.log('箱线图点击:', params.name, params.data)
  emit('filterChange', 'boxplot', {
    category: params.name,
    data: params.data
  })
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
.boxplot-chart-container {
  width: 100%;
  height: 100%;
  position: relative;
}

.boxplot-chart {
  width: 100%;
  height: 100%;
  min-height: 400px;
}
</style>


