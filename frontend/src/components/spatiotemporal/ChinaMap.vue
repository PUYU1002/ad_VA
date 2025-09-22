<template>
  <div class="china-map-container">
    <div ref="mapRef" class="map-chart"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import type { CaseData } from '../../types/index.js'

// 定义props
interface Props {
  data: CaseData[]
  selectedProvince?: string
  selectedCity?: string
  amountRange?: [number, number]
  timeRange?: { start: string; end: string }
}

const props = withDefaults(defineProps<Props>(), {
  data: () => [],
  selectedProvince: '',
  selectedCity: '',
  amountRange: () => [0, 100],
  timeRange: () => ({ start: '', end: '' })
})

// 定义emits
const emit = defineEmits<{
  provinceClick: [province: string]
  cityClick: [city: string]
  caseClick: [caseData: CaseData]
  mapReady: []
}>()

// 响应式数据
const mapRef = ref<HTMLElement>()
let chartInstance: echarts.ECharts | null = null

// 地图数据
const heatmapData = ref<any[]>([])

// 初始化地图
const initMap = async () => {
  if (!mapRef.value) return

  // 创建图表实例
  chartInstance = echarts.init(mapRef.value)

  // 注册中国地图 - 使用内置的中国地图
  try {
    // 使用ECharts内置的中国地图
    const chinaMapData = await loadChinaMapData()
    echarts.registerMap('china', chinaMapData)
  } catch (error) {
    console.error('加载中国地图数据失败:', error)
    // 如果加载失败，使用简化的地图配置
    initSimpleMap()
    return
  }

  // 设置地图配置
  updateMapOption()
  
  // 添加点击事件监听
  chartInstance.on('click', handleMapClick)
  
  // 监听窗口大小变化
  window.addEventListener('resize', handleResize)
  
  emit('mapReady')
}

// 初始化简化地图（当无法加载完整地图数据时）
const initSimpleMap = () => {
  if (!chartInstance) return
  
  const option = {
    title: {
      text: '广告违规案例地理分布',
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
          return `${params.name}<br/>案例数量: ${params.value || 0}`
        }
        return ''
      }
    },
    dataZoom: [
      {
        type: 'inside',
        start: 0,
        end: 100
      },
      {
        type: 'slider',
        show: true,
        start: 0,
        end: 100,
        height: 20,
        bottom: 10,
        handleStyle: {
          color: '#1890ff'
        },
        textStyle: {
          color: '#333'
        }
      }
    ],
    series: [{
      name: '案例分布',
      type: 'map',
      map: 'china',
      data: heatmapData.value,
      roam: true,
      scaleLimit: {
        min: 0.5,
        max: 3
      },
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
  
  // 添加点击事件监听
  chartInstance.on('click', handleMapClick)
  
  // 监听窗口大小变化
  window.addEventListener('resize', handleResize)
  
  emit('mapReady')
}

// 加载中国地图数据
const loadChinaMapData = async () => {
  try {
    // 从CDN加载中国地图数据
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

// 更新地图配置
const updateMapOption = () => {
  if (!chartInstance) return

  console.log('更新地图配置，热力图数据:', heatmapData.value)

  const option = {
    title: {
      text: '广告违规案例地理分布',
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
          return `${params.name}<br/>案例数量: ${params.value || 0}`
        }
        return ''
      }
    },
    visualMap: {
      min: 0,
      max: Math.max(...heatmapData.value.map(item => item.value), 1),
      left: 'left',
      top: 'bottom',
      text: ['高', '低'],
      calculable: true,
      inRange: {
        color: ['#e6f7ff', '#1890ff', '#0050b3']
      }
    },
    toolbox: {
      show: true,
      orient: 'vertical',
      left: 'right',
      top: 'center',
      feature: {
        saveAsImage: {}
      }
    },
    dataZoom: [
      {
        type: 'inside',
        start: 0,
        end: 100,
        zoomOnMouseWheel: true,
        moveOnMouseMove: true,
        moveOnMouseWheel: false
      },
      {
        type: 'slider',
        show: true,
        start: 0,
        end: 100,
        height: 20,
        bottom: 10,
        handleStyle: {
          color: '#1890ff'
        },
        textStyle: {
          color: '#333'
        }
      }
    ],
    series: [{
      name: '案例分布',
      type: 'map',
      map: 'china',
      data: heatmapData.value,
      roam: true,
      scaleLimit: {
        min: 0.5,
        max: 3
      },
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
  console.log('地图配置已更新')
}


// 处理地图点击事件
const handleMapClick = (params: any) => {
  if (params.seriesType === 'map') {
    const province = params.name
    const provinceCases = props.data.filter(case_ => case_.province === province)
    
    console.log(`点击省份: ${province}, 案件数量: ${provinceCases.length}`)
    
    if (provinceCases.length > 0) {
      // 如果有多个案件，显示案件列表让用户选择
      if (provinceCases.length === 1) {
        // 只有一个案件，直接跳转
        emit('caseClick', provinceCases[0])
      } else {
        // 多个案件，触发省份点击事件，让父组件处理案件列表显示
        emit('provinceClick', province)
      }
    } else {
      // 如果没有案件，只触发省份点击事件
      emit('provinceClick', province)
    }
  }
}

// 处理窗口大小变化
const handleResize = () => {
  if (chartInstance) {
    chartInstance.resize()
  }
}

// 处理数据变化
const processData = () => {
  console.log('地图处理数据，输入数据量:', props.data.length, '时间范围:', props.timeRange)
  
  // 根据时间范围筛选数据
  let filteredData = props.data
  
  if (props.timeRange && props.timeRange.start && props.timeRange.end) {
    filteredData = props.data.filter(case_ => {
      if (!case_.punishment_date) return false
      const caseDate = new Date(case_.punishment_date).toISOString().split('T')[0]
      return caseDate >= props.timeRange.start && caseDate <= props.timeRange.end
    })
    console.log('时间筛选后数据量:', filteredData.length)
  }
  
  // 处理热力图数据 - 按省份统计案例数量
  const provinceCount: Record<string, number> = {}
  filteredData.forEach(case_ => {
    if (case_.province) {
      provinceCount[case_.province] = (provinceCount[case_.province] || 0) + 1
    }
  })

  heatmapData.value = Object.entries(provinceCount).map(([province, count]) => ({
    name: province,
    value: count
  }))
  
  console.log('地图热力图数据更新，省份数量:', heatmapData.value.length)
  
  // 更新地图配置
  if (chartInstance) {
    updateMapOption()
  }
}


// 监听props变化
watch(() => props.data, processData, { deep: true })
watch(() => props.timeRange, () => {
  console.log('地图时间范围变化:', props.timeRange)
  processData()
}, { deep: true })

// 组件挂载
onMounted(() => {
  nextTick(() => {
    initMap()
    processData()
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
  updateData: processData
})
</script>

<style scoped>
.china-map-container {
  width: 100%;
  height: 100%;
  position: relative;
  overflow: hidden;
  touch-action: none;
}

.map-chart {
  width: 100%;
  height: 100%;
  min-height: 400px;
  cursor: grab;
}

.map-chart:active {
  cursor: grabbing;
}

/* 防止地图容器与页面滚动冲突 */
.china-map-container * {
  touch-action: none;
}
</style>
