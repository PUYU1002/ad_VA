# 广告违规处罚数据分析VA框架

## 项目结构
```
my-va-framework/
├── backend/              # FastAPI后端
│   ├── main.py          # 主要API服务
│   └── requirements.txt # Python依赖
├── frontend/            # Vue 3前端
│   ├── src/
│   │   ├── views/       # 页面组件
│   │   ├── services/    # API服务
│   │   └── stores/      # 状态管理
│   └── package.json     # Node.js依赖
└── data/               # 处理后的数据
    ├── overview.csv    # 案例概览数据
    └── cases/         # 案例详情JSON文件(1902个)
```

## 快速启动

### 方法1：使用启动脚本
1. **启动后端**: 双击 `start_backend.bat`
2. **启动前端**: 双击 `start_frontend.bat`

### 方法2：手动启动

#### 启动后端 (端口8000)
```bash
cd backend
pip install -r requirements.txt
python main.py
```

#### 启动前端 (端口5173)
```bash
cd frontend
npm install  # 如果还未安装依赖
npm run dev
```

## 访问地址

- **前端应用**: http://localhost:5173
- **后端API文档**: http://localhost:8000/docs
- **API健康检查**: http://localhost:8000/api/health

## 功能特性

### 数据概览页面 (/)
- 📊 统计卡片：总案例数、处罚金额统计、平台数量
- 🔍 多维度筛选：平台、违规类型、产品品类、关键词搜索
- 📋 案例列表：分页表格，支持点击查看详情
- 🎯 可视化分析：点击"进入可视化分析"跳转到VA页面

### API端点
- `GET /api/cases` - 获取案例概览
- `GET /api/case/{id}` - 获取案例详情  
- `GET /api/statistics/overview` - 获取统计数据
- `GET /api/search/cases` - 搜索和筛选案例
- `GET /api/analysis/platform-comparison` - 平台对比分析

### 技术栈
- **后端**: FastAPI + Pandas + Python 3.8+
- **前端**: Vue 3 + Element Plus + D3.js + Pinia
- **数据**: CSV + JSON格式，1902个处罚案例

## 开发说明

### Node.js版本兼容
- 项目已适配Node.js 18.x版本
- 如遇到版本问题，请使用 `--legacy-peer-deps` 参数安装依赖

### 数据结构
每个案例包含以下维度：
- 基本信息：处罚ID、平台、广告主、被处罚实体
- 处罚信息：处罚金额、违规类型、处罚程度
- 广告信息：广告内容、模态类型、产品品类
- 违规信息：违规关键词、违规分类

## 下一步开发
- [ ] VA可视化页面实现
- [ ] D3.js图表组件
- [ ] 交互式数据探索
- [ ] 案例详情弹窗
- [ ] 数据导出功能


