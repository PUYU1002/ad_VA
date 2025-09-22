<template>
  <div class="case-detail">
    <!-- 页面头部 -->
    <div class="detail-header">
      <el-button @click="goBack" type="primary">
        返回首页
      </el-button>
      <h1>案例详情</h1>
      <div class="case-id">案例ID: {{ caseId }}</div>
    </div>

    <!-- 加载状态 -->
    <el-skeleton v-if="loading" :rows="10" animated />

    <!-- 错误状态 -->
    <el-alert
      v-else-if="error"
      :title="error"
      type="error"
      show-icon
      :closable="false"
    />

    <!-- 案例详情内容 -->
    <div v-else-if="caseData" class="detail-content">
      <!-- 基本信息 -->
      <el-card class="info-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>基本信息</span>
          </div>
        </template>
        <div class="info-grid">
          <div class="info-item">
            <label>案例标题:</label>
            <span>{{ caseData.title || '未提供' }}</span>
          </div>
          <div class="info-item">
            <label>文档编号:</label>
            <span>{{ caseData.document_no || '未提供' }}</span>
          </div>
          <div class="info-item">
            <label>处罚对象:</label>
            <span>{{ caseData.punishment_object || '未提供' }}</span>
          </div>
          <div class="info-item">
            <label>执法机关:</label>
            <span>{{ caseData.punish_organ || '未提供' }}</span>
          </div>
          <div class="info-item">
            <label>执法级别:</label>
            <span>{{ caseData.enforcement_level || '未提供' }}</span>
          </div>
          <div class="info-item">
            <label>处罚类型:</label>
            <span>{{ caseData.punishment_type || '未提供' }}</span>
          </div>
          <div class="info-item">
            <label>处罚日期:</label>
            <span>{{ caseData.punishment_date || '未提供' }}</span>
          </div>
          <div class="info-item">
            <label>相关链接:</label>
            <el-link v-if="caseData.url" :href="caseData.url" target="_blank">
              查看原文
            </el-link>
            <span v-else>未提供</span>
          </div>
        </div>
      </el-card>

      <!-- 地理信息 -->
      <el-card class="info-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>地理信息</span>
          </div>
        </template>
        <div class="info-grid">
          <div class="info-item">
            <label>省份:</label>
            <span>{{ caseData.province || '未提供' }}</span>
          </div>
          <div class="info-item">
            <label>城市:</label>
            <span>{{ caseData.city || '未提供' }}</span>
          </div>
          <div class="info-item">
            <label>原始地区:</label>
            <span>{{ caseData.original_region || '未提供' }}</span>
          </div>
          <div class="info-item">
            <label>匹配类型:</label>
            <el-tag :type="getMatchTypeTagType(caseData.geo_match_type)">
              {{ caseData.geo_match_type || '未提供' }}
            </el-tag>
          </div>
        </div>
      </el-card>

      <!-- 法律依据 -->
      <el-card class="info-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>法律依据</span>
          </div>
        </template>
        <div class="info-grid">
          <div class="info-item full-width">
            <label>原始法律条文:</label>
            <p class="law-text">{{ caseData.original_laws || '未提供' }}</p>
          </div>
          <div class="info-item full-width" v-if="caseData.law_articles && caseData.law_articles.length > 0">
            <label>法律条文列表:</label>
            <div class="law-articles">
              <el-tag
                v-for="(article, index) in caseData.law_articles"
                :key="index"
                class="law-tag"
                type="info"
              >
                {{ article }}
              </el-tag>
            </div>
          </div>
          <div class="info-item">
            <label>主要法律:</label>
            <span>{{ caseData.main_law || '未提供' }}</span>
          </div>
        </div>
      </el-card>

      <!-- 处罚信息 -->
      <el-card class="info-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>处罚信息</span>
          </div>
        </template>
        <div class="info-grid">
          <div class="info-item">
            <label>原始金额:</label>
            <span>{{ caseData.original_amount || '未提供' }}</span>
          </div>
          <div class="info-item">
            <label>标准化金额:</label>
            <span class="amount-value">{{ formatAmount(caseData.penalty_amount) }}</span>
          </div>
          <div class="info-item">
            <label>金额单位:</label>
            <span>{{ caseData.penalty_unit || '未提供' }}</span>
          </div>
          <div class="info-item">
            <label>金额类型:</label>
            <span>{{ caseData.amount_type || '未提供' }}</span>
          </div>
        </div>
      </el-card>

      <!-- 广告信息 -->
      <el-card class="info-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>广告信息</span>
          </div>
        </template>
        <div class="info-grid">
          <div class="info-item full-width">
            <label>广告内容:</label>
            <p class="ad-content">{{ caseData.ad_content || '未提供' }}</p>
          </div>
          <div class="info-item">
            <label>广告平台:</label>
            <span>{{ caseData.ad_platform || '未提供' }}</span>
          </div>
          <div class="info-item">
            <label>广告账号:</label>
            <span>{{ caseData.ad_account || '未提供' }}</span>
          </div>
          <div class="info-item">
            <label>产品品类:</label>
            <span>{{ caseData.product_category || '未提供' }}</span>
          </div>
          <div class="info-item" v-if="caseData.ad_modality && caseData.ad_modality.length > 0">
            <label>广告模态:</label>
            <div class="tag-list">
              <el-tag
                v-for="(modality, index) in caseData.ad_modality"
                :key="index"
                type="success"
                class="info-tag"
              >
                {{ modality }}
              </el-tag>
            </div>
          </div>
          <div class="info-item" v-if="caseData.ad_type && caseData.ad_type.length > 0">
            <label>广告类型:</label>
            <div class="tag-list">
              <el-tag
                v-for="(type, index) in caseData.ad_type"
                :key="index"
                type="warning"
                class="info-tag"
              >
                {{ type }}
              </el-tag>
            </div>
          </div>
        </div>
      </el-card>

      <!-- 违规信息 -->
      <el-card class="info-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>违规信息</span>
          </div>
        </template>
        <div class="info-grid">
          <div class="info-item" v-if="caseData.violation_keywords && caseData.violation_keywords.length > 0">
            <label>违规关键词:</label>
            <div class="tag-list">
              <el-tag
                v-for="(keyword, index) in caseData.violation_keywords"
                :key="index"
                type="danger"
                class="info-tag"
              >
                {{ keyword }}
              </el-tag>
            </div>
          </div>
          <div class="info-item" v-if="caseData.violation_types && caseData.violation_types.length > 0">
            <label>违规类型:</label>
            <div class="tag-list">
              <el-tag
                v-for="(type, index) in caseData.violation_types"
                :key="index"
                type="danger"
                class="info-tag"
              >
                {{ type }}
              </el-tag>
            </div>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { DataService } from '../services/dataService.js'
import { ElCard, ElButton, ElSkeleton, ElAlert, ElTag, ElLink } from 'element-plus'
import type { CaseData } from '../types/index'

const router = useRouter()
const route = useRoute()

// 响应式数据
const caseId = ref<string>('')
const caseData = ref<CaseData | null>(null)
const loading = ref(false)
const error = ref<string | null>(null)

// 获取案例ID
caseId.value = route.params.id as string

// 加载案例详情
const loadCaseDetail = async () => {
  if (!caseId.value) {
    error.value = '案例ID不能为空'
    return
  }

  loading.value = true
  error.value = null

  try {
    const response = await DataService.getCaseDetail(caseId.value)
    caseData.value = response.data
  } catch (err) {
    console.error('加载案例详情失败:', err)
    error.value = '加载案例详情失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

// 返回首页
const goBack = () => {
  router.push('/')
}

// 格式化金额
const formatAmount = (amount: number | null | undefined): string => {
  if (amount === null || amount === undefined) return '未提供'
  return `${amount.toFixed(2)}万元`
}

// 获取匹配类型标签类型
const getMatchTypeTagType = (matchType: string | null | undefined): string => {
  if (!matchType) return 'info'
  switch (matchType) {
    case '精确匹配':
      return 'success'
    case '模糊匹配':
      return 'warning'
    case '未匹配':
      return 'danger'
    default:
      return 'info'
  }
}

// 组件挂载时加载数据
onMounted(() => {
  loadCaseDetail()
})
</script>

<style scoped>
.case-detail {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.detail-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 1px solid #e4e7ed;
}

.detail-header h1 {
  margin: 0;
  font-size: 24px;
  color: #303133;
}

.case-id {
  margin-left: auto;
  color: #909399;
  font-size: 14px;
}

.detail-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.info-card {
  margin-bottom: 0;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  color: #303133;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 16px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.info-item.full-width {
  grid-column: 1 / -1;
}

.info-item label {
  font-weight: 600;
  color: #606266;
  font-size: 14px;
}

.info-item span {
  color: #303133;
  word-break: break-all;
}

.law-text {
  background: #f5f7fa;
  padding: 12px;
  border-radius: 4px;
  margin: 0;
  line-height: 1.6;
  color: #303133;
}

.law-articles {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
}

.law-tag {
  margin: 0;
}

.ad-content {
  background: #f5f7fa;
  padding: 12px;
  border-radius: 4px;
  margin: 0;
  line-height: 1.6;
  color: #303133;
  max-height: 200px;
  overflow-y: auto;
}

.tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
}

.info-tag {
  margin: 0;
}

.amount-value {
  font-weight: 600;
  color: #e6a23c;
  font-size: 16px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .case-detail {
    padding: 10px;
  }
  
  .detail-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .case-id {
    margin-left: 0;
  }
  
  .info-grid {
    grid-template-columns: 1fr;
  }
}
</style>
