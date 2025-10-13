// 案例数据类型定义
export interface CaseData {
  // 基本信息
  gid: number;
  title: string;
  document_no: string;
  punishment_object: string;
  punish_organ: string;
  enforcement_level: string;
  punishment_type: string;
  punishment_date: string;
  url: string;
  check_fulltext: string;

  // 地理信息
  province: string;
  city: string;
  original_region: string;
  geo_match_type: string;

  // 法律依据
  original_laws: string;
  law_articles: string[];
  main_law: string;

  // 处罚信息
  original_amount: string;
  penalty_amount: number;
  penalty_unit: string;
  amount_type: string;

  // 广告信息
  ad_content: string;
  ad_platform: string;
  ad_account: string;
  ad_modality: string[];
  ad_type: string[];
  product_category: string;

  // 违规信息
  violation_keywords: string[];
  violation_types: string[];
}

// API响应类型
export interface ApiResponse<T> {
  data?: T;
  message?: string;
  success: boolean;
}

// 案例概览响应
export interface CasesOverviewResponse {
  total: number;
  cases: CaseData[];
}

// 案例详情响应
export interface CaseDetailResponse {
  case_id: string;
  data: CaseData;
}

// 统计概览响应
export interface StatisticsOverviewResponse {
  total_cases: number;
  total_amount: number;
  avg_amount: number;
  categories: {
    [key: string]: {
      name: string;
      fields: {
        [field: string]: FieldStatistics;
      };
    };
  };
}

// 字段统计信息
export interface FieldStatistics {
  total_count: number;
  unique_count: number;
  null_count: number;
  null_ratio: number;
  mean?: number;
  median?: number;
  std?: number;
  min?: number;
  max?: number;
  top_values?: { [key: string]: number };
  max_freq?: number;
  max_ratio?: number;
}

// 字段分布响应
export interface FieldDistributionResponse {
  field: string;
  distribution: { [key: string]: number };
  total: number;
  unique_count: number;
}

// 交叉关系响应
export interface CrossRelationshipResponse {
  field1: string;
  field2: string;
  crosstab: { [key: string]: { [key: string]: number } };
  shape: [number, number];
}

// 搜索参数
export interface SearchParams {
  q?: string;
  province?: string;
  city?: string;
  enforcement_level?: string;
  punishment_type?: string;
  ad_platform?: string;
  product_category?: string;
  min_amount?: number;
  max_amount?: number;
}

// 分页参数
export interface PaginationParams {
  page: number;
  pageSize: number;
}

// 筛选选项
export interface FilterOptions {
  provinces: string[];
  cities: string[];
  enforcement_levels: string[];
  punishment_types: string[];
  ad_platforms: string[];
  product_categories: string[];
  violation_types: string[];
}

// 图表数据类型
export interface ChartDataPoint {
  name: string;
  value: number;
  [key: string]: any;
}

export interface TimeSeriesDataPoint {
  date: string;
  value: number;
  [key: string]: any;
}

// 地图数据类型
export interface MapDataPoint {
  name: string;
  value: number;
  coordinates?: [number, number];
  [key: string]: any;
}

// 路由参数
export interface RouteParams {
  id?: string;
}

// 组件Props类型
export interface ChartProps {
  data: ChartDataPoint[];
  width?: number;
  height?: number;
  onFilter?: (filteredData: ChartDataPoint[]) => void;
  onDrillDown?: (data: ChartDataPoint) => void;
}

export interface MapProps {
  data: MapDataPoint[];
  width?: number;
  height?: number;
  onRegionClick?: (region: string) => void;
}

// 状态管理类型
export interface CaseStoreState {
  cases: CaseData[];
  selectedCases: CaseData[];
  currentCase: CaseData | null;
  filters: SearchParams;
  loading: boolean;
  error: string | null;
}

export interface CaseStoreActions {
  setCases: (cases: CaseData[]) => void;
  setSelectedCases: (cases: CaseData[]) => void;
  setCurrentCase: (case_: CaseData | null) => void;
  setFilters: (filters: SearchParams) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  clearFilters: () => void;
}



