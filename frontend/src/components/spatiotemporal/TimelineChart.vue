<template>
  <div class="timeline-chart-container">
    <div ref="chartRef" class="timeline-chart"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import type { CaseData } from '../../types/index.js'

// 定义props
interface Props {
  data: CaseData[]
  timeRange?: { start: string; end: string }
}

const props = withDefaults(defineProps<Props>(), {
  data: () => [],
  timeRange: () => ({ start: '', end: '' })
})

// 定义emits
const emit = defineEmits<{
  timePointClick: [date: string, cases: CaseData[]]
  timeRangeChange: [start: string, end: string]
}>()

// 响应式数据
const chartRef = ref<HTMLElement>()
let chartInstance: echarts.ECharts | null = null

// 时间轴数据
const timelineData = ref<any[]>([])

// 初始化图表
const initChart = () => {
  if (!chartRef.value) return

  chartInstance = echarts.init(chartRef.value)
  updateChartOption()
  
  // 添加点击事件监听
  chartInstance.on('click', handleChartClick)
  
  // 添加数据缩放事件监听
  chartInstance.on('dataZoom', handleDataZoom)
  
  // 监听窗口大小变化
  window.addEventListener('resize', handleResize)
}

// 更新图表配置
const updateChartOption = () => {
  if (!chartInstance) return

  console.log('更新时间轴配置，数据点数量:', timelineData.value.length)

  const option = {
    title: {
      text: '案例时间趋势',
      left: 'center',
      top: 10,
      textStyle: {
        fontSize: 14,
        color: '#333'
      }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        label: {
          backgroundColor: '#6a7985'
        }
      },
      formatter: (params: any) => {
        if (params && params.length > 0) {
          const data = params[0]
          return `
            <div>
              <strong>${data.axisValue}</strong><br/>
              案例数量: ${data.value}<br/>
              点击查看详情
            </div>
          `
        }
        return ''
      }
    },
    legend: {
      data: ['案例数量', '处罚金额'],
      top: 30
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '20%',
      containLabel: true
    },
    toolbox: {
      feature: {
        saveAsImage: {
          title: '保存为图片'
        },
        dataZoom: {
          title: {
            zoom: '区域缩放',
            back: '区域缩放还原'
          }
        }
      }
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: timelineData.value.map(item => item.date),
      axisLabel: {
        rotate: 45,
        formatter: (value: string) => {
          if (!value) return ''
          // 确保日期格式正确
          const date = new Date(value)
          if (isNaN(date.getTime())) return value
          return date.toLocaleDateString('zh-CN', { month: '2-digit', day: '2-digit' })
        },
        interval: 'auto'
      },
      axisTick: {
        alignWithLabel: true
      }
    },
    yAxis: [
      {
        type: 'value',
        name: '案例数量',
        position: 'left',
        axisLabel: {
          formatter: '{value}'
        }
      },
      {
        type: 'value',
        name: '处罚金额(万元)',
        position: 'right',
        axisLabel: {
          formatter: '{value}万'
        }
      }
    ],
    dataZoom: [
      {
        type: 'slider',
        show: true,
        start: 0,
        end: 100,
        height: 30,
        bottom: 10,
        handleStyle: {
          color: '#1890ff'
        },
        textStyle: {
          color: '#333'
        },
        brushSelect: false,
        zoomLock: false
      }
    ],
    series: [
      {
        name: '案例数量',
        type: 'line',
        yAxisIndex: 0,
        data: timelineData.value.map(item => item.count),
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        lineStyle: {
          width: 2,
          color: '#1890ff'
        },
        itemStyle: {
          color: '#1890ff'
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(24, 144, 255, 0.3)' },
              { offset: 1, color: 'rgba(24, 144, 255, 0.1)' }
            ]
          }
        }
      },
      {
        name: '处罚金额',
        type: 'bar',
        yAxisIndex: 1,
        data: timelineData.value.map(item => item.amount),
        itemStyle: {
          color: '#52c41a'
        }
      }
    ]
  }

  chartInstance.setOption(option, true)
}

// 处理图表点击事件
const handleChartClick = (params: any) => {
  if (params.componentType === 'series') {
    const date = params.name
    const cases = getCasesByDate(date)
    emit('timePointClick', date, cases)
  }
}

// 处理数据缩放事件
const handleDataZoom = (params: any) => {
  console.log('时间轴缩放事件:', params)
  
  let startPercent, endPercent
  
  if (params.batch && params.batch.length > 0) {
    // 批量操作
    const zoomInfo = params.batch[0]
    startPercent = zoomInfo.start
    endPercent = zoomInfo.end
  } else if (params.start !== undefined && params.end !== undefined) {
    // 单个操作
    startPercent = params.start
    endPercent = params.end
  } else {
    return
  }
  
  // 计算实际的时间范围
  const totalDataPoints = timelineData.value.length
  if (totalDataPoints === 0) return
  
  const startIndex = Math.floor((startPercent / 100) * totalDataPoints)
  const endIndex = Math.floor((endPercent / 100) * totalDataPoints)
  
  console.log('缩放计算:', {
    startPercent,
    endPercent,
    totalDataPoints,
    startIndex,
    endIndex
  })
  
  if (startIndex >= 0 && endIndex < totalDataPoints && startIndex < endIndex) {
    const startDate = timelineData.value[startIndex].date
    const endDate = timelineData.value[endIndex].date
    
    console.log('时间轴缩放:', startPercent, '% -', endPercent, '%', '对应时间:', startDate, '-', endDate)
    
    // 发送时间范围变化事件
    emit('timeRangeChange', startDate, endDate)
  }
}

// 根据日期获取案例
const getCasesByDate = (date: string): CaseData[] => {
  return props.data.filter(case_ => {
    if (!case_.punishment_date) return false
    const caseDate = new Date(case_.punishment_date).toISOString().split('T')[0]
    return caseDate === date
  })
}

// 处理窗口大小变化
const handleResize = () => {
  if (chartInstance) {
    chartInstance.resize()
  }
}

// 处理数据变化
const processData = () => {
  console.log('处理时间轴数据，输入数据量:', props.data.length)
  
  // 按日期分组统计
  const dateGroups: Record<string, { count: number; amount: number; cases: CaseData[] }> = {}
  
  props.data.forEach(case_ => {
    if (!case_.punishment_date) return
    
    const date = new Date(case_.punishment_date).toISOString().split('T')[0]
    if (!dateGroups[date]) {
      dateGroups[date] = { count: 0, amount: 0, cases: [] }
    }
    
    dateGroups[date].count++
    dateGroups[date].amount += case_.penalty_amount || 0
    dateGroups[date].cases.push(case_)
  })

  // 转换为时间轴数据
  timelineData.value = Object.entries(dateGroups)
    .map(([date, data]) => ({
      date,
      count: data.count,
      amount: Math.round(data.amount * 100) / 100, // 保留两位小数
      cases: data.cases
    }))
    .sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime())

  console.log('时间轴数据处理完成，数据点数量:', timelineData.value.length)

  // 更新图表配置
  updateChartOption()

  // 更新时间范围
  if (timelineData.value.length > 0) {
    const startDate = timelineData.value[0].date
    const endDate = timelineData.value[timelineData.value.length - 1].date
    emit('timeRangeChange', startDate, endDate)
  }
}


// 监听props变化
watch(() => props.data, processData, { deep: true })

// 组件挂载
onMounted(() => {
  nextTick(() => {
    initChart()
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

// 重置时间轴到初始状态
const resetTimeline = () => {
  if (chartInstance) {
    chartInstance.dispatchAction({
      type: 'dataZoom',
      start: 0,
      end: 100
    })
  }
}

// 暴露方法给父组件
defineExpose({
  resize: handleResize,
  updateData: processData,
  resetTimeline
})
</script>

<style scoped>
.timeline-chart-container {
  width: 100%;
  height: 100%;
  position: relative;
}

.timeline-chart {
  width: 100%;
  height: 100%;
  min-height: 150px;
}
</style>
