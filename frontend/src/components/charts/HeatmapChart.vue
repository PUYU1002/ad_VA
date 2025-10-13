<template>
  <div class="heatmap-chart-container">
    <div ref="chartRef" class="heatmap-chart"></div>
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
const initChart = async () => {
  if (!chartRef.value) return

  chartInstance = echarts.init(chartRef.value)
  
  // 注册中国地图
  try {
    const chinaMapData = await loadChinaMapData()
    echarts.registerMap('china', chinaMapData)
  } catch (error) {
    console.error('加载中国地图数据失败:', error)
  }
  
  updateChartOption()
  
  // 添加点击事件监听
  chartInstance.on('click', handleChartClick)
  
  // 监听窗口大小变化
  window.addEventListener('resize', handleResize)
}

// 加载中国地图数据
const loadChinaMapData = async () => {
  try {
    const response = await fetch('https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json')
    if (!response.ok) {
      throw new Error('Failed to load map data')
    }
    return await response.json()
  } catch (error) {
    console.error('加载中国地图数据失败:', error)
    // 返回一个简化的数据结构作为备用
    return {
      type: "FeatureCollection",
      features: [
        {
          type: "Feature",
          properties: { name: "中国" },
          geometry: {
            type: "Polygon",
            coordinates: [[[73, 18], [135, 18], [135, 54], [73, 54], [73, 18]]]
          }
        }
      ]
    }
  }
}

// 更新图表配置
const updateChartOption = () => {
  if (!chartInstance || !props.data) return

  const mapData = processData()
  const maxValue = Math.max(...mapData.map(item => item.value), 1)
  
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
        if (params.seriesType === 'map') {
          return `
            <div>
              <strong>${params.name}</strong><br/>
              案件数量: ${params.value || 0}
            </div>
          `
        }
        return ''
      }
    },
    visualMap: {
      min: 0,
      max: maxValue,
      left: 'left',
      top: 'bottom',
      text: ['高', '低'],
      calculable: true,
      inRange: {
        color: ['#e6f7ff', '#1890ff', '#0050b3']
      }
    },
    series: [{
      name: '案件数量',
      type: 'map',
      map: 'china',
      data: mapData,
      itemStyle: {
        areaColor: '#f0f0f0',
        borderColor: '#fff',
        borderWidth: 1
      },
      emphasis: {
        itemStyle: {
          areaColor: '#1890ff'
        }
      },
      label: {
        show: true,
        fontSize: 12,
        color: '#333'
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
  return Object.entries(distribution).map(([name, value]) => ({
    name,
    value
  }))
}

// 处理图表点击事件
const handleChartClick = (params: any) => {
  if (params.seriesType === 'map') {
    console.log('热力图点击:', params.name, params.value)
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
.heatmap-chart-container {
  width: 100%;
  height: 100%;
  position: relative;
}

.heatmap-chart {
  width: 100%;
  height: 100%;
  min-height: 400px;
}
</style>


