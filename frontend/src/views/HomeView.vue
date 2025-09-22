<template>
  <div class="home-container">

    <!-- 统计概览 -->
    <section class="stats-section" v-if="statistics">
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-number">{{ statistics.total_cases || 0 }}</div>
          <div class="stat-label">总案例数</div>
        </div>
        <div class="stat-card">
          <div class="stat-number">{{ (statistics.total_amount || 0).toFixed(2) }}万</div>
          <div class="stat-label">总处罚金额</div>
        </div>
        <div class="stat-card">
          <div class="stat-number">{{ (statistics.avg_amount || 0).toFixed(2) }}万</div>
          <div class="stat-label">平均金额</div>
        </div>
        <div class="stat-card">
          <div class="stat-number">{{ filteredCases.length }}</div>
          <div class="stat-label">筛选结果</div>
        </div>
      </div>
    </section>

    <!-- 筛选器 -->
    <section class="filter-section">
      <div class="filter-header">
        <h3>数据筛选</h3>
        <button @click="resetFilters" class="reset-btn">重置筛选</button>
      </div>
      
      <div class="filter-grid">
        <div class="filter-group">
          <label>搜索关键词</label>
          <input 
            v-model="searchQuery"
            @input="handleSearch"
            placeholder="搜索案例标题、处罚对象..."
            class="search-input"
          />
        </div>
        
        <div class="filter-group">
          <label>省份</label>
          <select v-model="filters.province" @change="handleFilterChange" class="select-input">
            <option value="">选择省份</option>
            <option v-for="province in filterOptions.provinces" :key="province" :value="province">
              {{ province }}
            </option>
          </select>
        </div>
        
        <div class="filter-group">
          <label>城市</label>
          <select v-model="filters.city" @change="handleFilterChange" class="select-input">
            <option value="">选择城市</option>
            <option v-for="city in filterOptions.cities" :key="city" :value="city">
              {{ city }}
            </option>
          </select>
        </div>
        
        <div class="filter-group">
          <label>执法级别</label>
          <select v-model="filters.enforcement_level" @change="handleFilterChange" class="select-input">
            <option value="">选择执法级别</option>
            <option v-for="level in filterOptions.enforcement_levels" :key="level" :value="level">
              {{ level }}
            </option>
          </select>
        </div>
        
        <div class="filter-group">
          <label>广告平台</label>
          <select v-model="filters.ad_platform" @change="handleFilterChange" class="select-input">
            <option value="">选择平台</option>
            <option v-for="platform in filterOptions.ad_platforms" :key="platform" :value="platform">
              {{ platform }}
            </option>
          </select>
        </div>
        
        <div class="filter-group amount-filter">
          <label>处罚金额范围（万元）</label>
          <div class="amount-range">
            <input 
              type="range" 
              v-model="amountRange[0]" 
              :min="0" 
              :max="maxAmount" 
              @input="handleAmountRangeChange"
              class="range-input"
            />
            <input 
              type="range" 
              v-model="amountRange[1]" 
              :min="0" 
              :max="maxAmount" 
              @input="handleAmountRangeChange"
              class="range-input"
            />
            <div class="amount-display">
              {{ amountRange[0] }}万元 - {{ amountRange[1] }}万元
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 数据表格 -->
    <section class="table-section">
      <div class="table-header">
        <h3>案例列表 ({{ filteredCases.length }} 条记录)</h3>
        <button @click="refreshData" :disabled="loading" class="refresh-btn">
          {{ loading ? '加载中...' : '刷新数据' }}
        </button>
      </div>

      <div class="table-container">
        <table class="data-table">
          <thead>
            <tr>
              <th>案例ID</th>
              <th>案例标题</th>
              <th>处罚对象</th>
              <th>省份</th>
              <th>城市</th>
              <th>执法级别</th>
              <th>处罚金额</th>
              <th>广告平台</th>
              <th>产品品类</th>
              <th>违规类型</th>
              <th>处罚日期</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="case_ in paginatedCases" :key="case_.gid" @click="viewCaseDetail(case_.gid)" class="table-row">
              <td class="case-id">{{ case_.gid }}</td>
              <td class="case-title">{{ case_.title || '未提供' }}</td>
              <td class="case-object">{{ case_.punishment_object || '未提供' }}</td>
              <td>{{ case_.province || '未提供' }}</td>
              <td>{{ case_.city || '未提供' }}</td>
              <td>
                <span :class="getEnforcementLevelClass(case_.enforcement_level)">
                  {{ case_.enforcement_level || '未提供' }}
                </span>
              </td>
              <td class="amount-cell">{{ formatAmount(case_.penalty_amount) }}</td>
              <td>{{ case_.ad_platform || '未提供' }}</td>
              <td>{{ case_.product_category || '未提供' }}</td>
              <td class="violation-types">
                <span v-for="type in (case_.violation_types || []).slice(0, 2)" :key="type" class="violation-tag">
                  {{ type }}
                </span>
                <span v-if="(case_.violation_types || []).length > 2" class="more-indicator">
                  +{{ (case_.violation_types || []).length - 2 }}
                </span>
              </td>
              <td>{{ formatDate(case_.punishment_date) }}</td>
              <td>
                <button @click.stop="viewCaseDetail(case_.gid)" class="detail-btn">
                  详情
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- 分页 -->
      <div class="pagination">
        <div class="pagination-info">
          显示 {{ (currentPage - 1) * pageSize + 1 }} - {{ Math.min(currentPage * pageSize, filteredCases.length) }} 条，共 {{ filteredCases.length }} 条
        </div>
        <div class="pagination-controls">
          <button 
            @click="handleCurrentChange(currentPage - 1)" 
            :disabled="currentPage <= 1"
            class="page-btn"
          >
            上一页
          </button>
          <span class="page-info">{{ currentPage }} / {{ totalPages }}</span>
          <button 
            @click="handleCurrentChange(currentPage + 1)" 
            :disabled="currentPage >= totalPages"
            class="page-btn"
          >
            下一页
          </button>
        </div>
        <div class="page-size-selector">
          <label>每页显示：</label>
          <select v-model="pageSize" @change="handleSizeChange" class="page-size-select">
            <option :value="20">20条</option>
            <option :value="50">50条</option>
            <option :value="100">100条</option>
          </select>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { DataService } from '../services/dataService.js'

const router = useRouter()

// 响应式数据
const cases = ref([])
const statistics = ref({})
const loading = ref(false)
const searchQuery = ref('')
const amountRange = ref([0, 100])
const maxAmount = ref(100)

// 筛选参数
const filters = ref({
  province: '',
  city: '',
  enforcement_level: '',
  ad_platform: ''
})

// 筛选选项
const filterOptions = ref({
  provinces: [],
  cities: [],
  enforcement_levels: [],
  ad_platforms: []
})

// 分页参数
const currentPage = ref(1)
const pageSize = ref(20)

// 计算属性 - 筛选后的案例
const filteredCases = computed(() => {
  let filtered = cases.value

  // 关键词搜索
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    filtered = filtered.filter(case_ => 
      (case_.title && case_.title.toLowerCase().includes(query)) ||
      (case_.punishment_object && case_.punishment_object.toLowerCase().includes(query))
    )
  }

  // 省份筛选
  if (filters.value.province) {
    filtered = filtered.filter(case_ => case_.province === filters.value.province)
  }

  // 城市筛选
  if (filters.value.city) {
    filtered = filtered.filter(case_ => case_.city === filters.value.city)
  }

  // 执法级别筛选
  if (filters.value.enforcement_level) {
    filtered = filtered.filter(case_ => case_.enforcement_level === filters.value.enforcement_level)
  }

  // 广告平台筛选
  if (filters.value.ad_platform) {
    filtered = filtered.filter(case_ => case_.ad_platform === filters.value.ad_platform)
  }

  // 处罚金额范围筛选
  const [minAmount, maxAmount] = amountRange.value
  filtered = filtered.filter(case_ => {
    const amount = case_.penalty_amount || 0
    return amount >= minAmount && amount <= maxAmount
  })

  return filtered
})

// 计算属性 - 分页后的案例
const paginatedCases = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredCases.value.slice(start, end)
})

// 计算总页数
const totalPages = computed(() => {
  return Math.ceil(filteredCases.value.length / pageSize.value)
})

// 加载数据
const loadData = async () => {
  loading.value = true
  try {
    const [casesResponse, statsResponse] = await Promise.all([
      DataService.getCasesOverview(),
      DataService.getStatisticsOverview()
    ])

    cases.value = casesResponse.cases || []
    statistics.value = statsResponse || {}

    // 提取筛选选项
    extractFilterOptions()

    console.log(`数据加载成功，共 ${cases.value.length} 条记录`)
  } catch (error) {
    console.error('Failed to load data:', error)
    alert('数据加载失败')
  } finally {
    loading.value = false
  }
}

// 提取筛选选项
const extractFilterOptions = () => {
  const provinces = [...new Set(cases.value.map(c => c.province).filter(Boolean))]
  const cities = [...new Set(cases.value.map(c => c.city).filter(Boolean))]
  const enforcementLevels = [...new Set(cases.value.map(c => c.enforcement_level).filter(Boolean))]
  const platforms = [...new Set(cases.value.map(c => c.ad_platform).filter(Boolean))]

  filterOptions.value = {
    provinces: provinces.sort(),
    cities: cities.sort(),
    enforcement_levels: enforcementLevels.sort(),
    ad_platforms: platforms.sort()
  }

  // 计算最大金额用于滑块范围
  const amounts = cases.value.map(c => c.penalty_amount || 0).filter(a => a > 0)
  if (amounts.length > 0) {
    maxAmount.value = Math.ceil(Math.max(...amounts))
    amountRange.value = [0, maxAmount.value]
  }
}

// 处理搜索
const handleSearch = () => {
  currentPage.value = 1
}

// 处理筛选变化
const handleFilterChange = () => {
  currentPage.value = 1
}

// 处理金额范围变化
const handleAmountRangeChange = () => {
  currentPage.value = 1
}

// 重置筛选
const resetFilters = () => {
  searchQuery.value = ''
  filters.value = {
    province: '',
    city: '',
    enforcement_level: '',
    ad_platform: ''
  }
  amountRange.value = [0, maxAmount.value]
  currentPage.value = 1
}

// 刷新数据
const refreshData = () => {
  loadData()
}

// 查看案例详情
const viewCaseDetail = (caseId) => {
  router.push(`/case/${caseId}`)
}

// 分页处理
const handleSizeChange = () => {
  currentPage.value = 1
}

const handleCurrentChange = (page) => {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page
  }
}

// 格式化金额（万元）
const formatAmount = (amount) => {
  if (amount === null || amount === undefined) return '未提供'
  return `${amount.toFixed(2)}万元`
}

// 格式化日期
const formatDate = (date) => {
  if (!date) return '未提供'
  return date
}

// 获取执法级别样式类
const getEnforcementLevelClass = (level) => {
  if (!level) return 'level-tag'
  switch (level) {
    case '国家级':
      return 'level-tag level-national'
    case '省级':
      return 'level-tag level-provincial'
    case '市级':
      return 'level-tag level-municipal'
    case '区/县级':
      return 'level-tag level-district'
    default:
      return 'level-tag'
  }
}

// 组件挂载时加载数据
onMounted(() => {
  loadData()
})
</script>

<style scoped>
/* 基础样式重置 */
* {
  box-sizing: border-box;
}

.home-container {
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Helvetica Neue', Arial, sans-serif;
  line-height: 1.6;
  color: #000000;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  min-height: calc(100vh - 64px);
  box-sizing: border-box;
  overflow-x: hidden;
}

/* 页面标题 */
.page-header {
  text-align: center;
  margin-bottom: 40px;
  padding: 40px 24px;
  background: #000000;
  color: #ffffff;
  border-radius: 0;
  width: 100%;
}

.page-header h1 {
  margin: 0;
  font-size: 2.5rem;
  font-weight: 300;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

/* 统计概览 */
.stats-section {
  margin-bottom: 32px;
  padding: 24px 24px 0 24px;
  width: 100%;
  background: #ffffff;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 24px;
}

.stat-card {
  background: #ffffff;
  padding: 32px 24px;
  border-radius: 0;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  border: 2px solid #000000;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.15);
  background: #f8f9fa;
}

.stat-number {
  font-size: 2.75rem;
  font-weight: 300;
  color: #000000;
  margin-bottom: 8px;
  letter-spacing: 0.05em;
  font-family: 'SF Mono', 'Monaco', 'Inconsolata', monospace;
}

.stat-label {
  font-size: 0.875rem;
  color: #666666;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.1em;
}

/* 筛选器 */
.filter-section {
  background: #ffffff;
  padding: 32px 24px;
  border-radius: 0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-bottom: 32px;
  border: 2px solid #000000;
  width: 100%;
  margin-left: 0;
  margin-right: 0;
}

.filter-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 28px;
  padding-bottom: 16px;
  border-bottom: 2px solid #000000;
}

.filter-header h3 {
  margin: 0;
  font-size: 1.375rem;
  color: #000000;
  font-weight: 300;
  text-transform: uppercase;
  letter-spacing: 0.1em;
}

.reset-btn {
  background: #000000;
  color: #ffffff;
  border: 2px solid #000000;
  padding: 10px 20px;
  border-radius: 0;
  cursor: pointer;
  font-size: 0.875rem;
  font-weight: 500;
  transition: all 0.2s ease;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.reset-btn:hover {
  background: #ffffff;
  color: #000000;
  transform: translateY(-1px);
}

.filter-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
}

.filter-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.filter-group label {
  font-weight: 600;
  color: #2c3e50;
  font-size: 0.9rem;
}

.search-input, .select-input {
  padding: 14px 16px;
  border: 2px solid #000000;
  border-radius: 0;
  font-size: 0.875rem;
  transition: all 0.2s ease;
  background: #ffffff;
  color: #000000;
  font-weight: 400;
}

.search-input:focus, .select-input:focus {
  outline: none;
  border-color: #000000;
  box-shadow: 0 0 0 3px rgba(0, 0, 0, 0.1);
  transform: translateY(-1px);
}

.search-input::placeholder {
  color: #666666;
}

.amount-filter {
  grid-column: 1 / -1;
}

.amount-range {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.range-input {
  width: 100%;
  height: 6px;
  border-radius: 3px;
  background: #e1e5e9;
  outline: none;
  appearance: none;
  -webkit-appearance: none;
}

.range-input::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #667eea;
  cursor: pointer;
}

.range-input::-moz-range-thumb {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #667eea;
  cursor: pointer;
  border: none;
}

.amount-display {
  text-align: center;
  font-weight: 600;
  color: #2c3e50;
  background: #f8f9fa;
  padding: 8px;
  border-radius: 6px;
}

/* 表格区域 */
.table-section {
  background: #ffffff;
  border-radius: 0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  border: 2px solid #000000;
  overflow: hidden;
  margin-bottom: 24px;
  width: 100%;
  margin-left: 0;
  margin-right: 0;
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 32px;
  background: #000000;
  border-bottom: 2px solid #000000;
  margin-bottom: 0;
}

.table-header h3 {
  margin: 0;
  color: #ffffff;
  font-size: 1.25rem;
  font-weight: 300;
  text-transform: uppercase;
  letter-spacing: 0.1em;
}

.refresh-btn {
  background: #ffffff;
  color: #000000;
  border: 2px solid #ffffff;
  padding: 10px 20px;
  border-radius: 0;
  cursor: pointer;
  font-size: 0.875rem;
  font-weight: 500;
  transition: all 0.2s ease;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.refresh-btn:hover:not(:disabled) {
  background: #000000;
  color: #ffffff;
  transform: translateY(-1px);
}

.refresh-btn:disabled {
  background: #666666;
  color: #ffffff;
  cursor: not-allowed;
  transform: none;
  border-color: #666666;
}

.table-container {
  overflow-x: auto;
  overflow-y: visible;
  width: 100%;
  max-width: 100%;
  margin-top: 0;
  padding-top: 0;
  border: 1px solid #e5e5e5;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

/* 优化横向滚动条样式 */
.table-container::-webkit-scrollbar {
  height: 8px;
}

.table-container::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 4px;
}

.table-container::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 4px;
}

.table-container::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

.data-table {
  width: 100%;
  min-width: 1600px;
  border-collapse: collapse;
  font-size: 0.875rem;
  table-layout: fixed;
}

.data-table th {
  background: #000000;
  color: #ffffff;
  padding: 16px 12px;
  text-align: left;
  font-weight: 300;
  font-size: 0.8rem;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  position: sticky;
  top: 0;
  z-index: 10;
  white-space: nowrap;
}

/* 设置各列的固定宽度 */
.data-table th:nth-child(1), .data-table td:nth-child(1) { width: 140px; } /* 案例ID */
.data-table th:nth-child(2), .data-table td:nth-child(2) { width: 250px; } /* 案例标题 */
.data-table th:nth-child(3), .data-table td:nth-child(3) { width: 200px; } /* 处罚对象 */
.data-table th:nth-child(4), .data-table td:nth-child(4) { width: 100px; }  /* 省份 */
.data-table th:nth-child(5), .data-table td:nth-child(5) { width: 100px; }  /* 城市 */
.data-table th:nth-child(6), .data-table td:nth-child(6) { width: 120px; } /* 执法级别 */
.data-table th:nth-child(7), .data-table td:nth-child(7) { width: 120px; } /* 处罚金额 */
.data-table th:nth-child(8), .data-table td:nth-child(8) { width: 120px; } /* 广告平台 */
.data-table th:nth-child(9), .data-table td:nth-child(9) { width: 120px; } /* 产品品类 */
.data-table th:nth-child(10), .data-table td:nth-child(10) { width: 200px; } /* 违规类型 */
.data-table th:nth-child(11), .data-table td:nth-child(11) { width: 140px; } /* 处罚日期 */
.data-table th:nth-child(12), .data-table td:nth-child(12) { width: 100px; }  /* 操作 */

.data-table td {
  padding: 16px 12px;
  border-bottom: 1px solid #e5e5e5;
  vertical-align: middle;
}

.table-row {
  cursor: pointer;
  transition: all 0.2s ease;
}

.table-row:hover {
  background: #f8f9fa;
  transform: scale(1.001);
}

.case-id {
  font-weight: 300;
  color: #000000;
  font-family: 'SF Mono', 'Monaco', 'Inconsolata', monospace;
}

.case-title {
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-weight: 400;
  color: #000000;
}

.case-object {
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: #666666;
}

.amount-cell {
  font-weight: 300;
  color: #000000;
  text-align: right;
  font-family: 'SF Mono', 'Monaco', 'Inconsolata', monospace;
}

.level-tag {
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.025em;
}

.level-national {
  background: linear-gradient(135deg, #ef4444, #dc2626);
  color: white;
}

.level-provincial {
  background: linear-gradient(135deg, #f59e0b, #d97706);
  color: white;
}

.level-municipal {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  color: white;
}

.level-district {
  background: linear-gradient(135deg, #10b981, #059669);
  color: white;
}

.violation-types {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  max-width: 100%;
}

.violation-tag {
  background: linear-gradient(135deg, #f3f4f6, #e5e7eb);
  color: #374151;
  padding: 4px 8px;
  border-radius: 6px;
  font-size: 0.75rem;
  font-weight: 500;
  border: 1px solid #d1d5db;
}

.more-indicator {
  color: #6b7280;
  font-size: 0.75rem;
  background: #f9fafb;
  padding: 4px 8px;
  border-radius: 6px;
  font-weight: 500;
  border: 1px solid #e5e7eb;
}

.detail-btn {
  background: linear-gradient(135deg, #4f46e5, #7c3aed);
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.75rem;
  font-weight: 600;
  transition: all 0.2s ease;
  box-shadow: 0 2px 4px rgba(79, 70, 229, 0.2);
}

.detail-btn:hover {
  background: linear-gradient(135deg, #7c3aed, #a855f7);
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(79, 70, 229, 0.3);
}

/* 分页 */
.pagination {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px 32px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-top: 1px solid #e5e7eb;
  flex-wrap: wrap;
  gap: 20px;
}

.pagination-info {
  color: #6b7280;
  font-size: 0.875rem;
  font-weight: 500;
}

.pagination-controls {
  display: flex;
  align-items: center;
  gap: 12px;
}

.page-btn {
  background: white;
  color: #374151;
  border: 2px solid #e5e7eb;
  padding: 10px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.875rem;
  font-weight: 600;
  transition: all 0.2s ease;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

.page-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #4f46e5, #7c3aed);
  color: white;
  border-color: #4f46e5;
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(79, 70, 229, 0.2);
}

.page-btn:disabled {
  background: #f9fafb;
  color: #9ca3af;
  cursor: not-allowed;
  border-color: #f3f4f6;
  transform: none;
  box-shadow: none;
}

.page-info {
  font-weight: 700;
  color: #111827;
  padding: 0 12px;
  font-size: 0.875rem;
}

.page-size-selector {
  display: flex;
  align-items: center;
  gap: 10px;
}

.page-size-selector label {
  color: #6b7280;
  font-size: 0.875rem;
  font-weight: 500;
}

.page-size-select {
  padding: 8px 12px;
  border: 2px solid #e5e7eb;
  border-radius: 6px;
  background: white;
  font-size: 0.875rem;
  font-weight: 500;
  color: #374151;
  transition: all 0.2s ease;
}

.page-size-select:focus {
  outline: none;
  border-color: #4f46e5;
  box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .home-container {
    width: 100%;
    max-width: 100%;
    padding: 0 20px;
  }
  
  .stats-section {
    padding: 24px 20px 0 20px;
  }
  
  .filter-section {
    padding: 32px 20px;
  }
  
  .stats-grid {
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 20px;
  }
  
  .filter-grid {
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 20px;
  }
}

@media (max-width: 768px) {
  .home-container {
    width: 100%;
    max-width: 100%;
    padding: 0 16px;
  }
  
  .page-header {
    padding: 20px 16px;
    margin-bottom: 24px;
  }
  
  .page-header h1 {
    font-size: 1.875rem;
  }
  
  .stats-section {
    padding: 24px 0 0 0;
  }
  
  .stats-grid {
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 16px;
  }
  
  .stat-card {
    padding: 24px 16px;
  }
  
  .stat-number {
    font-size: 2.25rem;
  }
  
  .stat-label {
    font-size: 0.8rem;
  }
  
  .filter-section {
    padding: 24px 16px;
  }
  
  .filter-grid {
    grid-template-columns: 1fr;
    gap: 20px;
  }
  
  .table-section {
    margin-bottom: 16px;
  }
  
  .table-header {
    padding: 20px 16px;
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .pagination {
    flex-direction: column;
    align-items: stretch;
    text-align: center;
    gap: 16px;
    padding: 20px 16px;
  }
  
  .pagination-controls {
    justify-content: center;
  }
  
  .data-table {
    font-size: 0.8rem;
    min-width: 1400px;
  }
  
  .data-table th {
    top: 0;
  }
  
  .data-table th,
  .data-table td {
    padding: 12px 8px;
  }
  
  .case-title,
  .case-object {
    max-width: 120px;
  }
  
  .violation-types {
    max-width: 150px;
  }
}

@media (max-width: 480px) {
  .home-container {
    width: 100%;
    max-width: 100%;
    padding: 0 12px;
  }
  
  .page-header {
    padding: 16px 12px;
  }
  
  .page-header h1 {
    font-size: 1.5rem;
  }
  
  .stats-section {
    padding: 24px 0 0 0;
  }
  
  .stats-grid {
    grid-template-columns: 1fr 1fr;
    gap: 12px;
  }
  
  .stat-card {
    padding: 20px 12px;
  }
  
  .stat-number {
    font-size: 1.875rem;
  }
  
  .filter-section {
    padding: 20px 12px;
  }
  
  .table-section {
    margin-bottom: 12px;
  }
  
  .table-header {
    padding: 16px 12px;
  }
  
  .pagination {
    padding: 16px 12px;
  }
  
  .data-table th {
    top: 0;
  }
  
  .data-table {
    min-width: 1200px;
  }
  
  .data-table th,
  .data-table td {
    padding: 8px 6px;
    font-size: 0.75rem;
  }
  
  .case-title,
  .case-object {
    max-width: 100px;
  }
  
  .violation-types {
    max-width: 120px;
  }
  
  .detail-btn {
    padding: 6px 12px;
    font-size: 0.7rem;
  }
}
</style>