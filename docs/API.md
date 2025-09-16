# API 文档

## 概述

天气数据爬虫Web应用提供RESTful API接口，支持天气数据爬取、分析、可视化和导出功能。

## 基础信息

- **基础URL**: `http://localhost:5000`
- **内容类型**: `application/json`
- **字符编码**: `UTF-8`

## API 端点

### 1. 主页

**GET** `/`

返回Web应用的主页面。

**响应**: HTML页面

---

### 2. 数据爬取

**POST** `/api/crawl`

爬取指定地区的天气数据。

**请求参数**:
```json
{
    "region": "徐家汇",
    "days": 7
}
```

**响应**:
```json
{
    "success": true,
    "message": "数据爬取成功",
    "data": [...],
    "summary": {
        "region": "徐家汇",
        "days": 7,
        "data_count": 7
    }
}
```

---

### 3. 数据分析

**POST** `/api/analyze`

对天气数据进行统计分析。

**请求参数**:
```json
{
    "region": "徐家汇",
    "days": 7
}
```

**响应**:
```json
{
    "success": true,
    "message": "数据分析完成",
    "analysis": {
        "temperature_stats": {...},
        "humidity_stats": {...},
        "weather_summary": {...}
    }
}
```

---

### 4. 图表生成

**POST** `/api/chart`

生成天气数据的可视化图表。

**请求参数**:
```json
{
    "region": "徐家汇",
    "days": 7
}
```

**响应**:
```json
{
    "success": true,
    "message": "图表生成成功",
    "chart_info": {
        "filename": "徐家汇_weather_analysis_20250916_123456.png",
        "path": "data/output/徐家汇_weather_analysis_20250916_123456.png"
    }
}
```

---

### 5. 一键完成

**POST** `/api/combined`

执行完整的数据爬取、分析和图表生成流程。

**请求参数**:
```json
{
    "region": "徐家汇",
    "days": 7
}
```

**响应**:
```json
{
    "success": true,
    "message": "操作完成",
    "data": [...],
    "analysis": {...},
    "chart_info": {...}
}
```

---

### 6. 数据导出

**POST** `/api/export`

导出天气数据到指定格式。

**请求参数**:
```json
{
    "region": "徐家汇",
    "days": 7,
    "export_type": "all",
    "format": "excel"
}
```

**导出类型**:
- `raw_data`: 原始数据
- `processed_data`: 处理后数据
- `analysis_report`: 分析报告
- `charts`: 图表
- `summary`: 数据摘要
- `all`: 完整数据包

**导出格式**:
- `csv`: CSV文件
- `excel`: Excel文件
- `json`: JSON文件
- `png`: 图片文件
- `zip`: 压缩包

**响应**:
```json
{
    "success": true,
    "message": "成功导出徐家汇地区天气数据",
    "export_info": {
        "filename": "Xujiahui_weather_all_20250916_123456.xlsx",
        "format": "excel",
        "size": 5945,
        "export_type": "all",
        "region": "徐家汇",
        "days": 7
    }
}
```

---

### 7. 导出信息

**GET** `/api/export/info`

获取导出功能的详细信息。

**响应**:
```json
{
    "success": true,
    "export_info": {
        "supported_formats": ["csv", "excel", "json", "png", "zip"],
        "supported_types": ["raw_data", "processed_data", "analysis_report", "charts", "summary", "all"],
        "type_format_mapping": {
            "raw_data": ["csv", "excel", "json", "zip"],
            "charts": ["png", "zip"],
            ...
        }
    }
}
```

---

### 8. 数据检查

**GET** `/api/export/check/{region}`

检查指定地区是否有可导出的数据。

**路径参数**:
- `region`: 地区名称

**响应**:
```json
{
    "success": true,
    "has_data": true,
    "message": "找到徐家汇地区的数据文件，可以导出"
}
```

---

### 9. 文件下载

**GET** `/api/download/{filename}`

下载导出的文件。

**路径参数**:
- `filename`: 文件名

**响应**: 文件下载

---

## 错误处理

所有API在发生错误时都会返回以下格式的响应：

```json
{
    "success": false,
    "message": "错误描述"
}
```

**常见错误码**:
- `400`: 请求参数错误
- `404`: 资源不存在
- `500`: 服务器内部错误

## 使用示例

### Python 示例

```python
import requests

# 爬取数据
response = requests.post('http://localhost:5000/api/crawl', json={
    'region': '徐家汇',
    'days': 7
})
data = response.json()

# 导出数据
export_response = requests.post('http://localhost:5000/api/export', json={
    'region': '徐家汇',
    'days': 7,
    'export_type': 'all',
    'format': 'excel'
})
export_data = export_response.json()
```

### JavaScript 示例

```javascript
// 爬取数据
fetch('/api/crawl', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        region: '徐家汇',
        days: 7
    })
})
.then(response => response.json())
.then(data => console.log(data));

// 导出数据
fetch('/api/export', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        region: '徐家汇',
        days: 7,
        export_type: 'all',
        format: 'excel'
    })
})
.then(response => response.json())
.then(data => console.log(data));
```