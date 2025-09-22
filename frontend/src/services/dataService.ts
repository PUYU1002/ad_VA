import { apiClient } from './apiClient.js';

export class DataService {
  // 获取案例概览数据
  static async getCasesOverview() {
    return apiClient.get('/cases');
  }

  // 获取案例详情
  static async getCaseDetail(caseId) {
    return apiClient.get(`/case/${caseId}`);
  }

  // 搜索案例
  static async searchCases(filters = {}) {
    const params = new URLSearchParams();

    Object.keys(filters).forEach(key => {
      if (filters[key] !== null && filters[key] !== undefined && filters[key] !== '') {
        params.append(key, filters[key]);
      }
    });

    const queryString = params.toString();
    const endpoint = queryString ? `/search/cases?${queryString}` : '/search/cases';

    return apiClient.get(endpoint);
  }

  // 获取统计概览
  static async getStatisticsOverview() {
    return apiClient.get('/statistics/overview');
  }

  // 获取分类数据
  static async getCategoryData(category) {
    return apiClient.get(`/categories/${category}`);
  }

  // 获取字段分布
  static async getFieldDistribution(fieldName, limit = 20) {
    return apiClient.get(`/field/${fieldName}/distribution?limit=${limit}`);
  }

  // 获取交叉关系分析
  static async getCrossRelationship(field1, field2) {
    return apiClient.get(`/analysis/cross-relationship?field1=${field1}&field2=${field2}`);
  }

  // 获取自定义交叉关系分析
  static async getCrossRelationshipAnalysis(fields, filters = {}) {
    return apiClient.post('/analysis/cross-relationship', {
      fields,
      filters
    });
  }

  // 健康检查
  static async healthCheck() {
    return apiClient.get('/health');
  }
}


