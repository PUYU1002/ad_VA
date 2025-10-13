<template>
  <div class="sankey-chart-container">
    <div ref="chartRef" class="sankey-chart"></div>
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

  const { nodes, links } = processData()
  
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
        if (params.dataType === 'node') {
          return `
            <div>
              <strong>${params.data.name}</strong><br/>
              数量: ${params.data.value}
            </div>
          `
        } else if (params.dataType === 'edge') {
          return `
            <div>
              <strong>${params.data.source} → ${params.data.target}</strong><br/>
              流量: ${params.data.value}
            </div>
          `
        }
        return ''
      }
    },
    series: [{
      type: 'sankey',
      data: nodes,
      links: links,
      emphasis: {
        focus: 'adjacency'
      },
      lineStyle: {
        color: 'gradient',
        curveness: 0.5
      },
      itemStyle: {
        borderWidth: 1,
        borderColor: '#aaa'
      },
      label: {
        fontSize: 12
      }
    }]
  }

  chartInstance.setOption(option, true)
}

// 处理数据
const processData = () => {
  if (!props.data || !props.data.relationships) {
    return { nodes: [], links: [] }
  }

  const relationships = props.data.relationships
  const nodes: any[] = []
  const links: any[] = []
  const nodeMap = new Map()

  // 处理关系数据
  relationships.forEach((rel: any) => {
    const source = rel.source
    const target = rel.target
    const value = rel.value

    // 添加源节点
    if (!nodeMap.has(source)) {
      nodeMap.set(source, { name: source, value: 0 })
    }
    nodeMap.get(source).value += value

    // 添加目标节点
    if (!nodeMap.has(target)) {
      nodeMap.set(target, { name: target, value: 0 })
    }
    nodeMap.get(target).value += value

    // 添加连接
    links.push({
      source,
      target,
      value
    })
  })

  // 转换节点数据
  nodes.push(...Array.from(nodeMap.values()))

  return { nodes, links }
}

// 处理图表点击事件
const handleChartClick = (params: any) => {
  if (params.dataType === 'node') {
    console.log('桑基图节点点击:', params.data.name)
    emit('filterChange', 'node', params.data.name)
  } else if (params.dataType === 'edge') {
    console.log('桑基图连接点击:', params.data.source, '→', params.data.target)
    emit('filterChange', 'edge', {
      source: params.data.source,
      target: params.data.target
    })
  }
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
.sankey-chart-container {
  width: 100%;
  height: 100%;
  position: relative;
}

.sankey-chart {
  width: 100%;
  height: 100%;
  min-height: 400px;
}
</style>


