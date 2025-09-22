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
      <el-card class="info-card main-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <el-icon class="header-icon"><User /></el-icon>
            <span>基本信息</span>
          </div>
        </template>
        <div class="info-sections">
          <!-- 案例基础信息 -->
          <div class="info-section">
            <h4 class="section-title">案例信息</h4>
            <div class="info-grid">
              <div class="info-item">
                <label>案例标题:</label>
                <span class="title-text">{{ caseData.title || '未提供' }}</span>
              </div>
              <div class="info-item">
                <label>文档编号:</label>
                <span>{{ caseData.document_no || '未提供' }}</span>
              </div>
              <div class="info-item">
                <label>处罚对象:</label>
                <span class="highlight-text">{{ caseData.punishment_object || '未提供' }}</span>
              </div>
              <div class="info-item">
                <label>相关链接:</label>
                <el-link v-if="caseData.url" :href="caseData.url" target="_blank" type="primary">
                  查看原文
                </el-link>
                <span v-else>未提供</span>
              </div>
            </div>
          </div>

          <!-- 地理信息 -->
          <div class="info-section">
            <h4 class="section-title">地理信息</h4>
            <div class="info-grid">
              <div class="info-item">
                <label>省份:</label>
                <el-tag type="success" size="large">{{ caseData.province || '未提供' }}</el-tag>
              </div>
              <div class="info-item">
                <label>城市:</label>
                <el-tag type="info" size="large">{{ caseData.city || '未提供' }}</el-tag>
              </div>
              <div class="info-item">
                <label>原始地区:</label>
                <span>{{ caseData.original_region || '未提供' }}</span>
              </div>
              <div class="info-item">
                <label>匹配类型:</label>
                <el-tag :type="getMatchTypeTagType(caseData.geo_match_type) as any" size="large">
                  {{ caseData.geo_match_type || '未提供' }}
                </el-tag>
              </div>
            </div>
          </div>
        </div>
      </el-card>

      <!-- 处罚信息 -->
      <el-card class="info-card main-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <el-icon class="header-icon"><Money /></el-icon>
            <span>处罚信息</span>
          </div>
        </template>
        <div class="info-sections">
          <!-- 处罚基础信息 -->
          <div class="info-section">
            <h4 class="section-title">处罚详情</h4>
            <div class="info-grid">
              <div class="info-item">
                <label>执法机关:</label>
                <span class="highlight-text">{{ caseData.punish_organ || '未提供' }}</span>
              </div>
              <div class="info-item">
                <label>执法级别:</label>
                <el-tag :type="getEnforcementLevelTagType(caseData.enforcement_level) as any" size="large">
                  {{ caseData.enforcement_level || '未提供' }}
                </el-tag>
              </div>
              <div class="info-item">
                <label>处罚类型:</label>
                <el-tag type="warning" size="large">{{ caseData.punishment_type || '未提供' }}</el-tag>
              </div>
              <div class="info-item">
                <label>处罚日期:</label>
                <span class="date-text">{{ formatDate(caseData.punishment_date) }}</span>
              </div>
            </div>
          </div>

          <!-- 金额信息 -->
          <div class="info-section">
            <h4 class="section-title">金额信息</h4>
            <div class="amount-display">
              <div class="amount-main">
                <span class="amount-label">处罚金额</span>
                <span class="amount-value">{{ formatAmount(caseData.penalty_amount) }}</span>
              </div>
              <div class="amount-details">
                <div class="info-item">
                  <label>原始金额:</label>
                  <span>{{ caseData.original_amount || '未提供' }}</span>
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
            </div>
          </div>

          <!-- 法律依据 -->
          <div class="info-section">
            <h4 class="section-title">法律依据</h4>
            <div class="law-content">
              <div class="info-item full-width" v-if="caseData.original_laws">
                <label>原始法律条文:</label>
                <div class="law-text">{{ caseData.original_laws }}</div>
              </div>
              <div class="info-item full-width" v-if="caseData.law_articles && caseData.law_articles.length > 0">
                <label>法律条文列表:</label>
                <div class="law-articles">
                  <el-tag
                    v-for="(article, index) in caseData.law_articles"
                    :key="index"
                    class="law-tag"
                    type="info"
                    size="large"
                  >
                    {{ article }}
                  </el-tag>
                </div>
              </div>
              <div class="info-item" v-if="caseData.main_law">
                <label>主要法律:</label>
                <span class="highlight-text">{{ caseData.main_law }}</span>
              </div>
            </div>
          </div>
        </div>
      </el-card>

      <!-- 广告信息 -->
      <el-card class="info-card main-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <el-icon class="header-icon"><VideoPlay /></el-icon>
            <span>广告信息</span>
          </div>
        </template>
        <div class="info-sections">
          <!-- 广告内容 -->
          <div class="info-section" v-if="caseData.ad_content">
            <h4 class="section-title">广告内容</h4>
            <div class="ad-content">{{ caseData.ad_content }}</div>
          </div>

          <!-- 广告基础信息 -->
          <div class="info-section">
            <h4 class="section-title">广告基础信息</h4>
            <div class="info-grid">
              <div class="info-item">
                <label>广告平台:</label>
                <el-tag type="primary" size="large">{{ caseData.ad_platform || '未提供' }}</el-tag>
              </div>
              <div class="info-item">
                <label>广告账号:</label>
                <span>{{ caseData.ad_account || '未提供' }}</span>
              </div>
              <div class="info-item">
                <label>产品品类:</label>
                <el-tag type="success" size="large">{{ caseData.product_category || '未提供' }}</el-tag>
              </div>
            </div>
          </div>

          <!-- 广告分类信息 -->
          <div class="info-section" v-if="caseData.ad_modality?.length > 0 || caseData.ad_type?.length > 0">
            <h4 class="section-title">广告分类</h4>
            <div class="info-grid">
              <div class="info-item" v-if="caseData.ad_modality && caseData.ad_modality.length > 0">
                <label>广告模态:</label>
                <div class="tag-list">
                  <el-tag
                    v-for="(modality, index) in caseData.ad_modality"
                    :key="index"
                    type="success"
                    class="info-tag"
                    size="large"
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
                    size="large"
                  >
                    {{ type }}
                  </el-tag>
                </div>
              </div>
            </div>
          </div>
        </div>
      </el-card>

      <!-- 违规信息 -->
      <el-card class="info-card main-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <el-icon class="header-icon"><Warning /></el-icon>
            <span>违规信息</span>
          </div>
        </template>
        <div class="info-sections">
          <!-- 违规关键词 -->
          <div class="info-section" v-if="caseData.violation_keywords && caseData.violation_keywords.length > 0">
            <h4 class="section-title">违规关键词</h4>
            <div class="violation-keywords">
              <el-tag
                v-for="(keyword, index) in caseData.violation_keywords"
                :key="index"
                type="danger"
                class="violation-tag"
                size="large"
                effect="dark"
              >
                {{ keyword }}
              </el-tag>
            </div>
          </div>

          <!-- 违规类型 -->
          <div class="info-section" v-if="caseData.violation_types && caseData.violation_types.length > 0">
            <h4 class="section-title">违规类型</h4>
            <div class="violation-types">
              <el-tag
                v-for="(type, index) in caseData.violation_types"
                :key="index"
                type="danger"
                class="violation-tag"
                size="large"
                effect="plain"
              >
                {{ type }}
              </el-tag>
            </div>
          </div>

          <!-- 无违规信息提示 -->
          <div v-if="(!caseData.violation_keywords || caseData.violation_keywords.length === 0) && 
                     (!caseData.violation_types || caseData.violation_types.length === 0)" 
               class="no-violation">
            <el-empty description="暂无违规信息" :image-size="100" />
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { DataService } from '../services/dataService.ts'
import { ElCard, ElButton, ElSkeleton, ElAlert, ElTag, ElLink, ElIcon, ElEmpty } from 'element-plus'
import { User, Money, VideoPlay, Warning } from '@element-plus/icons-vue'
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

// 获取执法级别标签类型
const getEnforcementLevelTagType = (level: string | null | undefined): string => {
  if (!level) return 'info'
  switch (level) {
    case '省级':
      return 'danger'
    case '市级':
      return 'warning'
    case '区/县级':
      return 'success'
    default:
      return 'info'
  }
}

// 格式化日期
const formatDate = (date: string | null | undefined): string => {
  if (!date) return '未提供'
  try {
    const dateObj = new Date(date)
    return dateObj.toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit'
    })
  } catch {
    return date
  }
}

// 组件挂载时加载数据
onMounted(() => {
  loadCaseDetail()
})
</script>

<style scoped>
.case-detail {
  max-width: 1400px;
  margin: 0 auto;
  padding: 24px;
  background: #f8f9fa;
  min-height: 100vh;
}

.detail-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 32px;
  padding: 24px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.08);
  border-left: 4px solid #409eff;
}

.detail-header h1 {
  margin: 0;
  font-size: 28px;
  color: #303133;
  font-weight: 600;
}

.case-id {
  margin-left: auto;
  color: #909399;
  font-size: 14px;
  background: #f5f7fa;
  padding: 8px 16px;
  border-radius: 20px;
}

.detail-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.main-card {
  border-radius: 12px;
  border: none;
  box-shadow: 0 4px 20px rgba(0,0,0,0.08);
  transition: all 0.3s ease;
}

.main-card:hover {
  box-shadow: 0 8px 30px rgba(0,0,0,0.12);
  transform: translateY(-2px);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 12px;
  font-weight: 600;
  color: #303133;
  font-size: 18px;
  padding: 20px 24px;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  border-radius: 12px 12px 0 0;
  border-bottom: 1px solid #e4e7ed;
}

.header-icon {
  font-size: 20px;
  color: #409eff;
}

.info-sections {
  padding: 24px;
}

.info-section {
  margin-bottom: 32px;
}

.info-section:last-child {
  margin-bottom: 0;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 16px 0;
  padding-bottom: 8px;
  border-bottom: 2px solid #409eff;
  display: inline-block;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 20px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 16px;
  background: #fafbfc;
  border-radius: 8px;
  border: 1px solid #e4e7ed;
  transition: all 0.2s ease;
}

.info-item:hover {
  background: #f0f2f5;
  border-color: #409eff;
}

.info-item.full-width {
  grid-column: 1 / -1;
}

.info-item label {
  font-weight: 600;
  color: #606266;
  font-size: 14px;
  margin-bottom: 4px;
}

.info-item span {
  color: #303133;
  word-break: break-all;
  line-height: 1.5;
}

.title-text {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  line-height: 1.4;
}

.highlight-text {
  font-weight: 600;
  color: #409eff;
  font-size: 15px;
}

.date-text {
  font-family: 'SF Mono', 'Monaco', 'Inconsolata', 'Roboto Mono', monospace;
  color: #67c23a;
  font-weight: 500;
}

/* 金额显示样式 */
.amount-display {
  background: linear-gradient(135deg, #fff7e6 0%, #fff2cc 100%);
  border: 2px solid #ffd700;
  border-radius: 12px;
  padding: 24px;
  margin: 16px 0;
}

.amount-main {
  text-align: center;
  margin-bottom: 20px;
}

.amount-label {
  display: block;
  font-size: 14px;
  color: #8b6914;
  margin-bottom: 8px;
  font-weight: 500;
}

.amount-value {
  font-size: 32px;
  font-weight: 700;
  color: #d48806;
  font-family: 'SF Mono', 'Monaco', 'Inconsolata', 'Roboto Mono', monospace;
  text-shadow: 0 1px 2px rgba(0,0,0,0.1);
}

.amount-details {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

/* 法律条文样式 */
.law-content {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 20px;
  border: 1px solid #e4e7ed;
}

.law-text {
  background: #ffffff;
  padding: 16px;
  border-radius: 8px;
  margin: 0;
  line-height: 1.8;
  color: #303133;
  border: 1px solid #e4e7ed;
  font-size: 14px;
  white-space: pre-wrap;
}

.law-articles {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 12px;
}

.law-tag {
  margin: 0;
  font-size: 13px;
  padding: 8px 16px;
  border-radius: 20px;
}

/* 广告内容样式 */
.ad-content {
  background: #ffffff;
  padding: 20px;
  border-radius: 8px;
  margin: 0;
  line-height: 1.8;
  color: #303133;
  border: 1px solid #e4e7ed;
  font-size: 14px;
  white-space: pre-wrap;
  max-height: 300px;
  overflow-y: auto;
  box-shadow: inset 0 1px 3px rgba(0,0,0,0.1);
}

/* 标签列表样式 */
.tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 12px;
}

.info-tag {
  margin: 0;
  font-size: 13px;
  padding: 8px 16px;
  border-radius: 20px;
  font-weight: 500;
}

/* 违规信息样式 */
.violation-keywords,
.violation-types {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 12px;
}

.violation-tag {
  margin: 0;
  font-size: 14px;
  padding: 10px 18px;
  border-radius: 25px;
  font-weight: 600;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
  transition: all 0.2s ease;
}

.violation-tag:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.2);
}

.no-violation {
  text-align: center;
  padding: 40px 20px;
  color: #909399;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .case-detail {
    padding: 20px;
  }
  
  .info-grid {
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  }
}

@media (max-width: 768px) {
  .case-detail {
    padding: 16px;
  }
  
  .detail-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
    padding: 20px;
  }
  
  .detail-header h1 {
    font-size: 24px;
  }
  
  .case-id {
    margin-left: 0;
  }
  
  .info-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .info-sections {
    padding: 16px;
  }
  
  .info-section {
    margin-bottom: 24px;
  }
  
  .amount-value {
    font-size: 24px;
  }
  
  .amount-details {
    grid-template-columns: 1fr;
  }
  
  .violation-keywords,
  .violation-types {
    gap: 8px;
  }
  
  .violation-tag {
    font-size: 12px;
    padding: 8px 14px;
  }
}

@media (max-width: 480px) {
  .case-detail {
    padding: 12px;
  }
  
  .detail-header {
    padding: 16px;
  }
  
  .detail-header h1 {
    font-size: 20px;
  }
  
  .card-header {
    font-size: 16px;
    padding: 16px 20px;
  }
  
  .info-sections {
    padding: 12px;
  }
  
  .amount-display {
    padding: 16px;
  }
  
  .amount-value {
    font-size: 20px;
  }
}
</style>
