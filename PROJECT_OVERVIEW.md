# 广告违规数据可视化分析框架 (VA Framework)

## 📋 项目概述

这是一个基于Vue 3 + FastAPI的广告违规数据可视化分析框架，用于分析和展示广告违规案例的多维度数据。项目参考了TCM Records VA项目的设计理念，实现了数据概览、多视图可视化分析等功能。

## 🛠️ 技术栈

### 前端技术栈
- **框架**: Vue 3 (Composition API)
- **UI库**: Element Plus 2.11.1
- **可视化**: D3.js 7.9.0
- **状态管理**: Pinia
- **路由**: Vue Router 4
- **构建工具**: Vite 4.5.0
- **开发语言**: TypeScript + JavaScript
- **样式**: CSS3 + Element Plus主题

### 后端技术栈
- **框架**: FastAPI
- **数据处理**: Pandas
- **数据格式**: JSON, CSV
- **服务器**: Uvicorn
- **CORS**: 支持跨域请求

### 开发环境
- **Node.js**: >=18.0.0
- **Python**: 3.8+
- **包管理**: npm, pip

## 📁 项目结构

```
my-va-framework/
├── backend/                    # 后端服务
│   ├── main.py                # FastAPI主应用
│   ├── requirements.txt       # Python依赖
│   └── run.py                 # 启动脚本
├── frontend/                  # 前端应用
│   ├── src/
│   │   ├── components/        # Vue组件
│   │   │   └── va/           # 可视化组件
│   │   │       ├── AmountChart.vue      # 金额分布图表
│   │   │       ├── PlatformChart.vue    # 平台分布图表
│   │   │       ├── ViolationChart.vue   # 违规类型图表
│   │   │       └── CategoryFlow.vue     # 产品品类流向图表
│   │   ├── views/            # 页面视图
│   │   │   ├── HomeView.vue  # 数据概览页面
│   │   │   └── VAView.vue    # 可视化分析页面
│   │   ├── services/         # API服务
│   │   │   ├── apiClient.js  # 通用API客户端
│   │   │   └── dataService.js # 数据服务
│   │   ├── stores/           # 状态管理
│   │   │   └── counter.ts    # 案例状态管理
│   │   ├── router/           # 路由配置
│   │   │   └── index.ts      # 路由定义
│   │   ├── utils/            # 工具函数
│   │   │   └── statsUtils.ts # 统计工具
│   │   └── types/            # 类型定义
│   │       └── index.ts      # TypeScript类型
│   ├── package.json          # 前端依赖配置
│   └── vite.config.ts        # Vite配置
├── data/                     # 数据文件
│   ├── overview.csv          # 数据概览
│   └── cases/               # 案例详情JSON文件
└── PROJECT_OVERVIEW.md       # 项目说明文档
```

## 📊 数据源

### 数据文件
- **overview.csv**: 包含所有案例的基本信息，1904条记录
- **cases/**: 包含每个案例的详细JSON文件

### 数据字段
- `punishment_id`: 处罚ID (主键)
- `platform`: 平台名称
- `advertiser`: 广告主
- `punished_entity`: 被处罚实体
- `punishment_amount_yuan`: 处罚金额(元)
- `violation_type`: 违规类型
- `product_category`: 产品品类
- `ad_type`: 广告类型
- `modality_type`: 模态类型
- `violation_keywords`: 违规关键词
- `ad_content`: 广告内容

## 🎯 功能模块

### 1. 数据概览页面 (HomeView.vue)
- **功能**: 展示所有案例的表格视图
- **特性**:
  - 多维度筛选器 (平台、违规类型、产品品类、金额范围等)
  - 统计信息展示 (总案例数、总金额、平均金额)
  - 响应式表格布局
  - 案例详情查看
- **状态**: ✅ 已完成

### 2. 可视化分析页面 (VAView.vue)
- **功能**: 多视图可视化分析
- **特性**:
  - 2x2网格布局的图表展示
  - 左侧案例列表侧边栏
  - 多视图协调交互
  - 筛选和下钻功能分离
- **状态**: ✅ 已完成

### 3. 可视化组件

#### AmountChart.vue - 金额分布分析
- **图表类型**: 直方图 / 箱线图
- **功能**: 分析处罚金额的分布特征
- **交互**: 左键筛选，右键下钻
- **状态**: ✅ 已完成

#### PlatformChart.vue - 平台分布分析
- **图表类型**: 饼图 / 柱状图
- **功能**: 分析不同平台的违规案例分布
- **交互**: 左键筛选，右键下钻
- **状态**: ✅ 已完成

#### ViolationChart.vue - 违规类型分析
- **图表类型**: 树状图 / 旭日图
- **功能**: 分析违规类型的层次结构
- **交互**: 左键筛选，右键下钻
- **状态**: ✅ 已完成

#### CategoryFlow.vue - 产品品类流向分析
- **图表类型**: 桑基图 / 弦图
- **功能**: 分析产品品类之间的关联关系
- **交互**: 左键筛选，右键下钻
- **状态**: ✅ 已完成

## 🔧 后端API

### 主要端点
- `GET /api/cases`: 获取所有案例概览
- `GET /api/case/{case_id}`: 获取特定案例详情
- `GET /api/statistics/overview`: 获取统计概览
- `GET /api/analysis/platform-comparison`: 获取平台对比分析

### 数据缓存
- 启动时预加载所有数据
- 支持CORS跨域请求
- 状态: ✅ 已完成

## 🎨 UI/UX设计

### 设计理念
- 参考TCM Records VA项目的设计风格
- 现代化、简洁的界面设计
- 响应式布局适配不同屏幕尺寸

### 配色方案
- 主色调: 现代蓝色系 (#1890ff, #52c41a, #faad14, #f5222d)
- 辅助色: 灰色系 (#f5f5f5, #d9d9d9, #8c8c8c)
- 状态色: 成功绿、警告橙、错误红

### 交互设计
- 左键: 筛选功能 (显示/隐藏数据)
- 右键: 下钻功能 (查看详细信息)
- 悬停: 高亮效果和提示信息

## ✅ 已完成功能

1. **数据概览页面**: 表格展示、筛选器、统计信息
2. **可视化分析页面**: 多视图布局、交互协调
3. **四个核心图表组件**: 金额、平台、违规类型、产品品类
4. **后端API服务**: 数据接口、统计计算
5. **响应式布局**: 适配不同屏幕尺寸
6. **交互逻辑**: 筛选和下钻功能分离
7. **弹窗系统**: 案例详情展示

## 🚧 待完成功能

### 高优先级
1. **视图切换问题**: 图表类型切换按钮不工作
   - 可能原因: D3.js版本兼容性问题
   - 需要检查: 浏览器控制台错误

2. **重置功能**: 重置视图和筛选功能
   - 需要实现: 清除所有筛选条件
   - 需要实现: 重置图表视图

### 中优先级
3. **数据筛选**: 实现真正的数据筛选功能
   - 当前: 只有UI层面的显示/隐藏
   - 需要: 实际的数据过滤逻辑

4. **导出功能**: 数据导出功能
   - 需要实现: 图表导出为图片
   - 需要实现: 数据导出为Excel/CSV

### 低优先级
5. **性能优化**: 大数据量处理
   - 需要实现: 虚拟滚动
   - 需要实现: 数据分页

6. **高级分析**: 更多分析维度
   - 需要实现: 时间序列分析
   - 需要实现: 关联规则挖掘

## 🚀 启动指南

### 后端启动
```bash
cd my-va-framework/backend
pip install -r requirements.txt
python run.py
```

### 前端启动
```bash
cd my-va-framework/frontend
npm install
npm run dev
```

### 访问地址
- 前端: http://localhost:5173
- 后端: http://localhost:8000
- API文档: http://localhost:8000/docs

## 🔍 调试指南

### 常见问题
1. **视图切换不工作**: 检查D3.js是否正确安装
2. **数据不显示**: 检查后端API是否正常启动
3. **样式问题**: 检查Element Plus是否正确引入

### 开发工具
- 浏览器开发者工具
- Vue DevTools
- FastAPI自动文档

## 📝 开发笔记

### 已解决的问题
1. Node.js版本兼容性问题 (Vite 4.5.0)
2. 响应式布局问题 (CSS Grid + Flexbox)
3. 筛选和下钻功能混淆问题
4. 弹窗遮住其他面板问题

### 技术决策
1. 选择Vue 3 Composition API而非Options API
2. 使用D3.js而非ECharts进行自定义可视化
3. 采用Element Plus作为UI组件库
4. 使用Pinia进行状态管理

## 📞 联系信息

如有问题或需要继续开发，请参考此文档了解项目当前状态和技术栈。

---
*最后更新: 2024年12月*
