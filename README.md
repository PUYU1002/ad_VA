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