from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import json
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Any, Union
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Advertisement Violation Analysis API",
    description="API for Advertisement Violation Records Visualization and Analysis",
    version="1.0.0",
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发环境允许所有域名，生产环境需要配置具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 数据路径配置
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
CASES_DIR = DATA_DIR / "cases"
OVERVIEW_PATH = DATA_DIR / "mysql_overview_table.csv"
STATISTICS_PATH = DATA_DIR / "statistics.json"
VIS_UTILS_DIR = DATA_DIR / "vis_utils"

# 数据源配置
DATA_SOURCE = "json"  # 可选: "csv" 或 "json"

# 全局数据缓存
_data_cache = {}

# 数据分类定义 - 基于实际JSON结构
DATA_CATEGORIES = {
    "basic_info": {
        "name": "基本信息",
        "fields": [
            "gid",
            "title",
            "document_no",
            "punishment_object",
            "punish_organ",
            "enforcement_level",
            "punishment_type",
            "punishment_date",
            "url",
            "check_fulltext",
        ],
    },
    "geographic_info": {
        "name": "地理信息",
        "fields": [
            "province",
            "city",
            "original_region",
            "geo_match_type",
        ],
    },
    "legal_basis": {
        "name": "法律依据",
        "fields": [
            "original_laws",
            "law_articles",
            "main_law",
        ],
    },
    "penalty_info": {
        "name": "处罚信息",
        "fields": [
            "original_amount",
            "penalty_amount",
            "penalty_unit",
            "amount_type",
        ],
    },
    "ad_content": {
        "name": "广告信息",
        "fields": [
            "ad_content",
            "ad_platform",
            "ad_account",
            "ad_modality",
            "ad_type",
            "product_category",
        ],
    },
    "violation_info": {
        "name": "违规信息",
        "fields": [
            "violation_keywords",
            "violation_types",
        ],
    },
}


def load_json_file(file_path: Path) -> Dict[str, Any]:
    """加载JSON文件"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error loading JSON file {file_path}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to load file: {file_path}")


def load_json_case_data(case_id: str) -> Dict[str, Any]:
    """加载单个案例的JSON数据并标准化"""
    try:
        # 尝试不同的文件名格式
        possible_files = [
            CASES_DIR / f"{case_id}.json",
            CASES_DIR / f"{int(case_id)}.json",  # 转换为整数格式
        ]

        case_file = None
        for file_path in possible_files:
            if file_path.exists():
                case_file = file_path
                break

        if case_file is None:
            raise HTTPException(status_code=404, detail=f"Case {case_id} not found")

        case_data = load_json_file(case_file)

        # 标准化数据类型
        standardized_data = standardize_case_data(case_data)

        return standardized_data
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error loading case data for {case_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to load case {case_id}")


def standardize_case_data(case_data: Dict[str, Any]) -> Dict[str, Any]:
    """标准化案例数据的类型"""
    standardized = {}

    # 基本信息
    if "basic_info" in case_data:
        basic_info = case_data["basic_info"]
        standardized.update(
            {
                "gid": int(case_data.get("gid", 0)),
                "title": str(basic_info.get("title", "")),
                "document_no": str(basic_info.get("document_no", "")),
                "punishment_date": basic_info.get("punishment_date", ""),
                "punishment_object": str(basic_info.get("punishment_object", "")),
                "punish_organ": str(basic_info.get("punish_organ", "")),
                "enforcement_level": str(basic_info.get("enforcement_level", "")),
                "punishment_type": str(basic_info.get("punishment_type", "")),
                "url": str(basic_info.get("url", "")),
                "check_fulltext": str(basic_info.get("check_fulltext", "")),
            }
        )

    # 地理信息
    if "geographic_info" in case_data:
        geo_info = case_data["geographic_info"]
        standardized.update(
            {
                "original_region": str(geo_info.get("original_region", "")),
                "province": str(geo_info.get("province", "")),
                "city": str(geo_info.get("city", "")),
                "geo_match_type": str(geo_info.get("geo_match_type", "")),
            }
        )

    # 法律依据
    if "legal_basis" in case_data:
        legal_info = case_data["legal_basis"]
        standardized.update(
            {
                "original_laws": str(legal_info.get("original_laws", "")),
                "law_articles": legal_info.get("law_articles", []),
                "main_law": str(legal_info.get("main_law", "")),
            }
        )

    # 广告信息
    if "ad_content" in case_data:
        ad_info = case_data["ad_content"]
        standardized.update(
            {
                "ad_content": str(ad_info.get("ad_content", "")),
                "ad_platform": str(ad_info.get("ad_platform", "")),
                "ad_account": str(ad_info.get("ad_account", "")),
                "ad_modality": ad_info.get("ad_modality", []),
                "ad_type": ad_info.get("ad_type", []),
                "product_category": str(ad_info.get("product_category", "")),
            }
        )

    # 违规信息
    if "violation_info" in case_data:
        violation_info = case_data["violation_info"]
        standardized.update(
            {
                "violation_keywords": violation_info.get("violation_keywords", []),
                "violation_types": violation_info.get("violation_types", []),
            }
        )

    # 处罚信息
    if "penalty_info" in case_data:
        penalty_info = case_data["penalty_info"]
        standardized.update(
            {
                "original_amount": str(penalty_info.get("original_amount", "")),
                "penalty_amount": (
                    float(penalty_info.get("standardized_amount", 0.0))
                    if penalty_info.get("standardized_amount") is not None
                    else 0.0
                ),
                "penalty_unit": str(penalty_info.get("amount_type", "")),
                "amount_type": str(penalty_info.get("amount_type", "")),
            }
        )

    return standardized


def load_json_overview_data() -> pd.DataFrame:
    """从JSON文件构建概览数据"""
    try:
        all_cases = []

        # 遍历所有JSON文件
        for json_file in CASES_DIR.glob("*.json"):
            try:
                case_data = load_json_file(json_file)
                standardized_data = standardize_case_data(case_data)
                all_cases.append(standardized_data)
            except Exception as e:
                logger.warning(f"Failed to load {json_file}: {e}")
                continue

        # 转换为DataFrame
        df = pd.DataFrame(all_cases)

        # 应用数据类型转换
        return standardize_dataframe_types(df)

    except Exception as e:
        logger.error(f"Error loading JSON overview data: {e}")
        raise HTTPException(status_code=500, detail="Failed to load JSON overview data")


def standardize_dataframe_types(df: pd.DataFrame) -> pd.DataFrame:
    """标准化DataFrame的数据类型"""
    # 数值型字段
    numeric_fields = {
        "gid": "int64",
        "standardized_amount": "float64",
        "penalty_amount": "float64",
        "law_articles_count": "int64",
        "violation_types_count": "int64",
        "violation_keywords_count": "int64",
    }

    # 日期型字段
    date_fields = ["punishment_date", "created_at", "updated_at"]

    # 字符串型字段
    string_fields = {
        "document_no": "string",
        "enforcement_level": "string",
        "punishment_type": "string",
        "original_region": "string",
        "province": "string",
        "city": "string",
        "geo_match_type": "string",
        "amount_type": "string",
        "ad_platform": "string",
        "ad_account": "string",
        "product_category": "string",
        "main_law": "string",
        "penalty_unit": "string",
    }

    # 文本型字段
    text_fields = [
        "title",
        "punishment_object",
        "punish_organ",
        "url",
        "check_fulltext",
        "original_laws",
        "ad_content",
    ]

    # 应用数据类型转换
    for field, dtype in numeric_fields.items():
        if field in df.columns:
            df[field] = pd.to_numeric(df[field], errors="coerce").astype(dtype)

    for field in date_fields:
        if field in df.columns:
            df[field] = pd.to_datetime(df[field], errors="coerce")

    for field, dtype in string_fields.items():
        if field in df.columns:
            df[field] = df[field].astype(dtype)

    for field in text_fields:
        if field in df.columns:
            df[field] = df[field].astype("string")

    # JSON字段保持为字符串，在需要时解析
    json_fields = [
        "law_articles",
        "ad_modality",
        "ad_type",
        "violation_keywords",
        "violation_types",
    ]
    for field in json_fields:
        if field in df.columns:
            df[field] = df[field].astype("string")

    return df


def load_csv_file(file_path: Path) -> pd.DataFrame:
    """加载CSV文件并标准化数据类型"""
    try:
        df = pd.read_csv(file_path, encoding="utf-8")

        # 基于MySQL表结构标准化数据类型
        # 数值型字段
        numeric_fields = {
            "gid": "int64",
            "standardized_amount": "float64",
            "penalty_amount": "float64",
            "law_articles_count": "int64",
            "violation_types_count": "int64",
            "violation_keywords_count": "int64",
        }

        # 日期型字段
        date_fields = ["punishment_date", "created_at", "updated_at"]

        # 字符串型字段（长度限制）
        string_fields = {
            "document_no": "string",
            "enforcement_level": "string",
            "punishment_type": "string",
            "original_region": "string",
            "province": "string",
            "city": "string",
            "geo_match_type": "string",
            "amount_type": "string",
            "ad_platform": "string",
            "ad_account": "string",
            "product_category": "string",
            "main_law": "string",
            "penalty_unit": "string",
        }

        # 文本型字段
        text_fields = [
            "title",
            "punishment_object",
            "punish_organ",
            "url",
            "check_fulltext",
            "original_laws",
            "ad_content",
        ]

        # 应用数据类型转换
        for field, dtype in numeric_fields.items():
            if field in df.columns:
                df[field] = pd.to_numeric(df[field], errors="coerce").astype(dtype)

        for field in date_fields:
            if field in df.columns:
                df[field] = pd.to_datetime(df[field], errors="coerce")

        for field, dtype in string_fields.items():
            if field in df.columns:
                df[field] = df[field].astype(dtype)

        for field in text_fields:
            if field in df.columns:
                df[field] = df[field].astype("string")

        # JSON字段保持为字符串，在需要时解析
        json_fields = [
            "law_articles",
            "ad_modality",
            "ad_type",
            "violation_keywords",
            "violation_types",
        ]
        for field in json_fields:
            if field in df.columns:
                df[field] = df[field].astype("string")

        return df
    except Exception as e:
        logger.error(f"Error loading CSV file {file_path}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to load file: {file_path}")


def get_cached_data(key: str, loader_func, *args):
    """获取缓存数据或加载数据"""
    if key not in _data_cache:
        _data_cache[key] = loader_func(*args)
    return _data_cache[key]


def get_overview_data():
    """根据配置获取概览数据"""
    if DATA_SOURCE == "json":
        return get_cached_data("overview_json", load_json_overview_data)
    else:
        return get_cached_data("overview_csv", load_csv_file, OVERVIEW_PATH)


def categorize_data_by_fields(data: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """根据字段分类数据"""
    categorized = {}
    for category, config in DATA_CATEGORIES.items():
        categorized[category] = {
            "name": config["name"],
            "data": {
                field: data.get(field) for field in config["fields"] if field in data
            },
        }
    return categorized


def parse_json_field(field_value: str) -> List[str]:
    """解析JSON字段（如违规类型、广告模态等）"""
    if not field_value or field_value == "":
        return []
    try:
        import ast

        return (
            ast.literal_eval(field_value)
            if isinstance(field_value, str)
            else field_value
        )
    except:
        return [field_value] if field_value else []


def get_statistics_for_field(df: pd.DataFrame, field: str) -> Dict[str, Any]:
    """获取字段的统计信息"""
    if field not in df.columns:
        return {"error": f"Field {field} not found"}

    series = df[field].dropna()
    if len(series) == 0:
        return {"error": f"No data for field {field}"}

    # 基础统计
    stats = {
        "total_count": int(len(series)),
        "unique_count": int(series.nunique()),
        "null_count": int(df[field].isnull().sum()),
        "null_ratio": float(df[field].isnull().sum() / len(df)),
    }

    # 如果是数值型字段
    if pd.api.types.is_numeric_dtype(series):
        stats.update(
            {
                "mean": float(series.mean()) if not pd.isna(series.mean()) else 0.0,
                "median": (
                    float(series.median()) if not pd.isna(series.median()) else 0.0
                ),
                "std": float(series.std()) if not pd.isna(series.std()) else 0.0,
                "min": float(series.min()) if not pd.isna(series.min()) else 0.0,
                "max": float(series.max()) if not pd.isna(series.max()) else 0.0,
            }
        )
    else:
        # 分类字段的分布
        value_counts = series.value_counts()
        # 确保所有值都是Python原生类型
        top_values = {}
        for key, value in value_counts.head(10).items():
            top_values[str(key)] = int(value)

        stats.update(
            {
                "top_values": top_values,
                "max_freq": int(value_counts.iloc[0]) if len(value_counts) > 0 else 0,
                "max_ratio": (
                    float(value_counts.iloc[0] / len(series))
                    if len(value_counts) > 0
                    else 0.0
                ),
            }
        )

    return stats


@app.on_event("startup")
async def startup_event():
    """应用启动时预加载数据"""
    logger.info("Starting Advertisement Violation Analysis API...")
    logger.info(f"Data source: {DATA_SOURCE}")

    # 预加载基础数据
    try:
        # 预加载概览数据
        get_overview_data()

        if STATISTICS_PATH.exists():
            get_cached_data("statistics", load_json_file, STATISTICS_PATH)

        logger.info("Data preloaded successfully")
    except Exception as e:
        logger.error(f"Failed to preload data: {e}")


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "Advertisement Violation Analysis API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.get("/api/cases")
async def get_cases_overview():
    """获取案例概览数据"""
    try:
        overview_df = get_overview_data()

        # 转换为字典列表，处理NaN值
        cases = []
        for _, row in overview_df.iterrows():
            case = {}
            for col in overview_df.columns:
                value = row[col]
                # 处理NaN和空值
                if pd.isna(value) or value == "" or value == "/":
                    case[col] = None
                else:
                    # 尝试保持原始数据类型，但确保gid是字符串
                    if col == "gid":
                        case[col] = str(value) if not pd.isna(value) else None
                    elif isinstance(value, (int, float)) and not pd.isna(value):
                        case[col] = value
                    else:
                        case[col] = str(value)
            cases.append(case)

        return {"total": len(cases), "cases": cases}
    except Exception as e:
        logger.error(f"Error getting cases overview: {e}")
        raise HTTPException(status_code=500, detail="Failed to get cases overview")


@app.get("/api/case/{case_id}")
async def get_case_detail(case_id: str):
    """获取特定案例的详细记录"""
    try:
        case_data = load_json_case_data(case_id)
        return {"case_id": case_id, "data": case_data}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting case detail for {case_id}: {e}")
        raise HTTPException(
            status_code=500, detail=f"Failed to get case {case_id} detail"
        )


@app.get("/api/statistics/overview")
async def get_statistics_overview():
    """获取统计概览数据"""
    try:
        overview_df = get_overview_data()

        # 基础统计
        total_cases = len(overview_df)
        total_amount = (
            overview_df["penalty_amount"].sum()
            if "penalty_amount" in overview_df.columns
            else 0
        )
        avg_amount = (
            overview_df["penalty_amount"].mean()
            if "penalty_amount" in overview_df.columns
            else 0
        )

        # 按数据分类统计
        statistics = {}
        for category, config in DATA_CATEGORIES.items():
            category_stats = {}
            for field in config["fields"]:
                if field in overview_df.columns:
                    category_stats[field] = get_statistics_for_field(overview_df, field)
            statistics[category] = {"name": config["name"], "fields": category_stats}

        return {
            "total_cases": total_cases,
            "total_amount": float(total_amount),
            "avg_amount": float(avg_amount),
            "categories": statistics,
        }
    except Exception as e:
        logger.error(f"Error getting statistics overview: {e}")
        raise HTTPException(status_code=500, detail="Failed to get statistics overview")


@app.get("/api/categories/{category}")
async def get_category_data(category: str):
    """获取特定分类的数据"""
    try:
        if category not in DATA_CATEGORIES:
            raise HTTPException(status_code=400, detail=f"Invalid category: {category}")

        overview_df = get_overview_data()
        config = DATA_CATEGORIES[category]

        # 获取该分类的字段数据
        category_data = {}
        for field in config["fields"]:
            if field in overview_df.columns:
                category_data[field] = get_statistics_for_field(overview_df, field)

        return {"category": category, "name": config["name"], "fields": category_data}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting category data for {category}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get {category} data")


@app.get("/api/field/{field_name}/distribution")
async def get_field_distribution(field_name: str, limit: int = 20):
    """获取字段的分布数据"""
    try:
        overview_df = get_overview_data()

        if field_name not in overview_df.columns:
            raise HTTPException(status_code=400, detail=f"Field {field_name} not found")

        series = overview_df[field_name].dropna()
        if len(series) == 0:
            return {"field": field_name, "distribution": {}, "total": 0}

        # 如果是数值型字段，返回区间分布
        if pd.api.types.is_numeric_dtype(series):
            # 创建区间
            bins = 10
            hist, bin_edges = pd.cut(series, bins=bins, retbins=True)
            distribution = hist.value_counts().sort_index().to_dict()
            bin_labels = [
                f"{bin_edges[i]:.2f}-{bin_edges[i+1]:.2f}"
                for i in range(len(bin_edges) - 1)
            ]
            distribution = {
                bin_labels[i]: int(count)
                for i, count in enumerate(distribution.values())
            }
        else:
            # 分类字段的分布
            distribution = series.value_counts().head(limit).to_dict()

        return {
            "field": field_name,
            "distribution": distribution,
            "total": len(series),
            "unique_count": series.nunique(),
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting field distribution for {field_name}: {e}")
        raise HTTPException(
            status_code=500, detail=f"Failed to get {field_name} distribution"
        )


@app.get("/api/analysis/cross-relationship")
async def get_cross_relationship(field1: str, field2: str):
    """获取两个字段的交叉关系分析"""
    try:
        overview_df = get_overview_data()

        if field1 not in overview_df.columns or field2 not in overview_df.columns:
            raise HTTPException(status_code=400, detail="One or both fields not found")

        # 创建交叉表
        crosstab = pd.crosstab(overview_df[field1], overview_df[field2])

        return {
            "field1": field1,
            "field2": field2,
            "crosstab": crosstab.to_dict(),
            "shape": crosstab.shape,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting cross-relationship for {field1} vs {field2}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get cross-relationship")


@app.get("/api/search/cases")
async def search_cases(
    q: Optional[str] = Query(None, description="搜索关键词"),
    province: Optional[str] = Query(None, description="省份筛选"),
    city: Optional[str] = Query(None, description="城市筛选"),
    enforcement_level: Optional[str] = Query(None, description="执法级别筛选"),
    punishment_type: Optional[str] = Query(None, description="处罚类型筛选"),
    ad_platform: Optional[str] = Query(None, description="广告平台筛选"),
    product_category: Optional[str] = Query(None, description="产品品类筛选"),
    min_amount: Optional[float] = Query(None, description="最小处罚金额"),
    max_amount: Optional[float] = Query(None, description="最大处罚金额"),
):
    """搜索案例"""
    try:
        overview_df = get_overview_data()

        # 应用筛选条件
        filtered_df = overview_df

        if province:
            filtered_df = filtered_df[filtered_df["province"] == province]

        if city:
            filtered_df = filtered_df[filtered_df["city"] == city]

        if enforcement_level:
            filtered_df = filtered_df[
                filtered_df["enforcement_level"] == enforcement_level
            ]

        if punishment_type:
            filtered_df = filtered_df[filtered_df["punishment_type"] == punishment_type]

        if ad_platform:
            filtered_df = filtered_df[filtered_df["ad_platform"] == ad_platform]

        if product_category:
            filtered_df = filtered_df[
                filtered_df["product_category"] == product_category
            ]

        if min_amount is not None and "penalty_amount" in filtered_df.columns:
            filtered_df = filtered_df[filtered_df["penalty_amount"] >= min_amount]

        if max_amount is not None and "penalty_amount" in filtered_df.columns:
            filtered_df = filtered_df[filtered_df["penalty_amount"] <= max_amount]

        if q:
            # 在多个字段中搜索
            search_columns = [
                "title",
                "punishment_object",
                "ad_content",
                "violation_keywords_text",
                "violation_types_text",
            ]
            mask = False
            for col in search_columns:
                if col in filtered_df.columns:
                    mask = mask | filtered_df[col].astype(str).str.contains(
                        q, case=False, na=False
                    )

            if isinstance(mask, bool) and not mask:
                # 如果没有找到搜索列，返回空结果
                filtered_df = filtered_df.iloc[0:0]
            else:
                filtered_df = filtered_df[mask]

        # 转换结果
        results = []
        for _, row in filtered_df.iterrows():
            case = {}
            for col in filtered_df.columns:
                value = row[col]
                if pd.isna(value) or value == "" or value == "/":
                    case[col] = None
                else:
                    if isinstance(value, (int, float)) and not pd.isna(value):
                        case[col] = value
                    else:
                        case[col] = str(value)
            results.append(case)

        return {"total": len(results), "cases": results}
    except Exception as e:
        logger.error(f"Error searching cases: {e}")
        raise HTTPException(status_code=500, detail="Failed to search cases")


@app.get("/api/analysis/platform-comparison")
async def get_platform_comparison():
    """获取平台对比分析数据"""
    try:
        overview_df = get_overview_data()

        # 按平台分组统计
        platform_stats = []

        if "platform" in overview_df.columns:
            platform_groups = overview_df.groupby("platform")

            for platform, group in platform_groups:
                stats = {
                    "platform": platform,
                    "case_count": len(group),
                    "avg_amount": 0,
                    "total_amount": 0,
                    "violation_types": {},
                    "product_categories": {},
                }

                # 处罚金额统计
                if "punishment_amount_yuan" in group.columns:
                    amount_data = group["punishment_amount_yuan"].dropna()
                    if len(amount_data) > 0:
                        stats["avg_amount"] = float(amount_data.mean())
                        stats["total_amount"] = float(amount_data.sum())

                # 违规类型分布
                if "violation_type" in group.columns:
                    stats["violation_types"] = (
                        group["violation_type"].dropna().value_counts().to_dict()
                    )

                # 产品品类分布
                if "product_category" in group.columns:
                    stats["product_categories"] = (
                        group["product_category"].dropna().value_counts().to_dict()
                    )

                platform_stats.append(stats)

        # 按案例数排序
        platform_stats.sort(key=lambda x: x["case_count"], reverse=True)

        return {"platforms": platform_stats}
    except Exception as e:
        logger.error(f"Error getting platform comparison: {e}")
        raise HTTPException(status_code=500, detail="Failed to get platform comparison")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
