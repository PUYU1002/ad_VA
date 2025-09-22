<template>
  <div class="bar-chart-container">
    <div ref="chartRef" class="bar-chart"></div>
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

  const { categories, values } = processData()
  
  // 如果是处罚类型，使用水平条形图
  const isHorizontal = props.title.includes('处罚类型')
  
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
              占比: ${((data.value / values.reduce((a: number, b: number) => a + b, 0)) * 100).toFixed(1)}%
            </div>
          `
        }
        return ''
      }
    },
    grid: {
      left: isHorizontal ? '15%' : '3%',
      right: '4%',
      bottom: isHorizontal ? '3%' : '10%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: isHorizontal ? 'value' : 'category',
      data: isHorizontal ? undefined : categories,
      name: isHorizontal ? '数量' : undefined,
      axisLabel: {
        rotate: isHorizontal ? 0 : 45,
        fontSize: 12
      },
      axisTick: {
        alignWithLabel: !isHorizontal
      }
    },
    yAxis: {
      type: isHorizontal ? 'category' : 'value',
      data: isHorizontal ? categories : undefined,
      name: isHorizontal ? undefined : '数量',
      axisLabel: {
        formatter: isHorizontal ? (value: string) => {
          // 截断过长的文本
          return value.length > 25 ? value.substring(0, 25) + '...' : value
        } : '{value}',
        fontSize: 12
      },
      // 如果是处罚金额，使用对数刻度
      scale: !isHorizontal && props.title.includes('处罚金额')
    },
    series: [{
      name: '数量',
      type: 'bar',
      data: values,
      itemStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: '#409eff' },
            { offset: 1, color: '#1890ff' }
          ]
        }
      },
      emphasis: {
        itemStyle: {
          color: '#0050b3'
        }
      },
      barWidth: isHorizontal ? '50%' : '60%'
    }]
  }

  chartInstance.setOption(option, true)
}

// 处理数据
const processData = () => {
  if (!props.data || !props.data.distribution) {
    return { categories: [], values: [] }
  }

  const distribution = props.data.distribution
  
  // 如果是法律条文或违规关键词，根据模式处理数据
  if ((props.title.includes('法律条文') || props.title.includes('违规关键词')) && props.isSplitMode) {
    return processArrayData(distribution)
  }
  
  // 如果是法律条文的组合模式，优化显示
  if (props.title.includes('法律条文') && !props.isSplitMode) {
    return processLawArticlesCombined(distribution)
  }
  
  // 如果是广告类型，合并"无"、"未提供"、"未知"
  if (props.title.includes('广告类型')) {
    return processAdTypeData(distribution)
  }
  
  const categories = Object.keys(distribution)
  const values = Object.values(distribution) as number[]

  return { categories, values }
}

// 处理广告类型数据，合并空值
const processAdTypeData = (distribution: any) => {
  const mergedData: Record<string, number> = {}
  let emptyCount = 0
  
  Object.entries(distribution).forEach(([key, value]) => {
    const lowerKey = key.toLowerCase()
    if (lowerKey === '无' || lowerKey === '未提供' || lowerKey === '未知' || lowerKey === '' || lowerKey === 'null') {
      emptyCount += value as number
    } else {
      mergedData[key] = (mergedData[key] || 0) + (value as number)
    }
  })
  
  if (emptyCount > 0) {
    mergedData['无/未提供/未知'] = emptyCount
  }
  
  return {
    categories: Object.keys(mergedData),
    values: Object.values(mergedData)
  }
}

// 处理法律条文组合模式数据
const processLawArticlesCombined = (distribution: any) => {
  // 按出现次数排序，取前10个组合
  const sortedCombinations = Object.entries(distribution)
    .sort(([,a], [,b]) => (b as number) - (a as number))
    .slice(0, 10)
  
  return {
    categories: sortedCombinations.map(([combination]) => {
      // 简化显示：只显示前3个条文
      const items = combination.replace(/[\[\]']/g, '').split(', ').filter(t => t.trim())
      if (items.length <= 3) {
        return items.join(' + ')
      } else {
        return items.slice(0, 3).join(' + ') + ` +${items.length - 3}个`
      }
    }),
    values: sortedCombinations.map(([, value]) => value)
  }
}

// 处理数组数据（通用方法）
const processArrayData = (distribution: any) => {
  const itemCounts: Record<string, number> = {}
  
  // 统计每个项目的出现次数
  Object.entries(distribution).forEach(([combination, count]) => {
    // 解析组合字符串，如 "['中华人民共和国广告法(2021修正)', '第28条']"
    const items = combination.replace(/[\[\]']/g, '').split(', ').filter(t => t.trim())
    items.forEach(item => {
      itemCounts[item] = (itemCounts[item] || 0) + (count as number)
    })
  })
  
  // 按出现次数排序，取前15个
  const sortedItems = Object.entries(itemCounts)
    .sort(([,a], [,b]) => b - a)
    .slice(0, 15)
  
  return {
    categories: sortedItems.map(([name]) => name),
    values: sortedItems.map(([, value]) => value)
  }
}

// 处理图表点击事件
const handleChartClick = (params: any) => {
  if (params.componentType === 'series') {
    console.log('条形图点击:', params.name, params.value)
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
.bar-chart-container {
  width: 100%;
  height: 100%;
  position: relative;
}

.bar-chart {
  width: 100%;
  height: 100%;
  min-height: 400px;
}
</style>
