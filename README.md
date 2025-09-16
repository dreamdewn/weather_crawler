# 天气数据爬虫Web应用

一个功能完整的天气数据爬虫Web应用，提供数据爬取、分析、可视化和导出功能。

## 🌟 主要特性

- **🌐 Web界面**: 直观的Web界面，无需命令行操作
- **📊 数据爬取**: 从中国气象局网站爬取历史天气数据
- **📈 数据分析**: 智能统计分析，生成详细报告
- **🎨 数据可视化**: 自动生成美观的图表和可视化
- **💾 多格式导出**: 支持CSV、Excel、JSON、PNG、ZIP等多种格式
- **🔧 智能验证**: 导出类型和格式的智能匹配验证
- **🧹 自动清理**: 自动清理旧数据文件，节省存储空间
- **⚡ 高性能**: 优化的爬虫算法，支持多地区并发爬取

## 🚀 快速开始

### 环境要求

- Python 3.8+
- 现代浏览器（Chrome、Firefox、Safari、Edge）

### 安装步骤

1. **克隆项目**
   ```bash
   git clone <repository-url>
   cd weather_crawler
   ```

2. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **启动应用**
   ```bash
   python app.py
   ```

4. **访问应用**
   打开浏览器访问：http://localhost:5000

## 📖 使用指南

### Web界面使用

1. **选择地区和天数**
   - 在地区下拉框中选择目标地区
   - 设置要爬取的天数（1-30天）

2. **执行操作**
   - **数据爬取**: 仅爬取原始天气数据
   - **数据分析**: 对现有数据进行统计分析
   - **图表生成**: 生成天气数据可视化图表
   - **一键完成**: 执行完整的爬取、分析、图表生成流程

3. **数据导出**
   - 选择导出类型：原始数据、分析报告、图表等
   - 选择导出格式：Excel、CSV、JSON、PDF、PNG、ZIP
   - 点击"导出数据"按钮下载文件

### 导出类型说明

| 导出类型 | 支持格式 | 说明 |
|---------|---------|------|
| **原始数据** | CSV, Excel, JSON, ZIP | 从网站爬取的原始天气数据 |
| **处理后数据** | CSV, Excel, JSON, ZIP | 经过清洗和格式化的数据 |
| **分析报告** | Excel, JSON, ZIP | 包含统计分析的详细报告 |
| **图表** | PNG, ZIP | 天气数据的可视化图表 |
| **数据摘要** | Excel, JSON, ZIP | 关键指标的摘要信息 |
| **完整数据包** | Excel, JSON, ZIP | 包含所有数据的完整包 |

## 🏗️ 项目结构

```
weather_crawler/
├── app.py                 # Flask Web应用主文件
├── requirements.txt       # Python依赖包
├── env.example           # 环境变量示例
├── README.md             # 项目说明文档
├── docs/                 # 文档目录
│   └── API.md           # API接口文档
├── config/               # 配置文件
│   └── config.py        # 应用配置
├── src/                  # 源代码目录
│   ├── crawler/         # 爬虫模块
│   │   ├── weather_crawler.py
│   │   └── data_parser.py
│   ├── analysis/        # 数据分析模块
│   │   ├── data_analyzer.py
│   │   └── quality_checker.py
│   ├── visualization/   # 数据可视化模块
│   │   └── plot_generator.py
│   └── utils/           # 工具模块
│       ├── data_exporter.py
│       ├── data_cleaner.py
│       └── file_handler.py
├── templates/            # HTML模板
│   └── index.html
├── static/               # 静态资源
└── data/                 # 数据存储目录
    ├── raw/             # 原始数据
    ├── processed/       # 处理后数据
    ├── output/          # 输出文件
    └── exports/         # 导出文件
```

## 🔧 配置说明

### 环境变量

创建 `.env` 文件（参考 `env.example`）：

```env
# Flask配置
FLASK_SECRET_KEY=your_secret_key_here
FLASK_DEBUG=True
FLASK_HOST=0.0.0.0
FLASK_PORT=5000

# 数据管理配置
DATA_RETENTION_DAYS=30
MAX_FILES_PER_TYPE=10
```

### 支持的地区

- 徐家汇（上海）
- 金山（上海）
- 更多地区可通过配置文件添加

## 📊 数据格式

### 天气数据结构

```json
{
    "date": "2025-09-16",
    "region": "徐家汇",
    "temperature": {
        "max": 28,
        "min": 22,
        "avg": 25
    },
    "humidity": 65,
    "weather": "多云",
    "wind": {
        "direction": "东南风",
        "speed": "3-4级"
    }
}
```

## 🛠️ 开发指南

### 添加新的数据源

1. 在 `src/crawler/` 目录下创建新的爬虫类
2. 继承 `WeatherCrawler` 基类
3. 实现 `crawl_data()` 方法
4. 在配置文件中注册新的数据源

### 添加新的导出格式

1. 在 `src/utils/data_exporter.py` 中添加新的导出方法
2. 更新 `type_format_mapping` 配置
3. 添加相应的文件处理逻辑

### 自定义分析算法

1. 在 `src/analysis/data_analyzer.py` 中添加新的分析方法
2. 更新分析报告生成逻辑
3. 在Web界面中添加相应的选项

## 🔍 API接口

详细的API接口文档请参考：[API文档](docs/API.md)

主要接口：
- `POST /api/crawl` - 数据爬取
- `POST /api/analyze` - 数据分析
- `POST /api/chart` - 图表生成
- `POST /api/export` - 数据导出
- `GET /api/export/info` - 导出信息

## 🐛 故障排除

### 常见问题

1. **爬取失败**
   - 检查网络连接
   - 确认目标网站可访问
   - 查看日志文件了解详细错误

2. **导出失败**
   - 确认已执行数据爬取操作
   - 检查导出类型和格式的匹配
   - 确认有足够的磁盘空间

3. **图表生成失败**
   - 确认matplotlib库已正确安装
   - 检查数据格式是否正确
   - 查看错误日志获取详细信息

### 日志查看

应用运行时会生成详细的日志信息，包括：
- 爬取进度
- 错误信息
- 性能统计

## 📝 更新日志

### v2.0.0 (2025-09-16)
- ✨ 全新的Web界面设计
- 🚀 优化了数据爬取性能
- 📊 增强了数据分析功能
- 💾 支持多种数据导出格式
- 🔧 添加了智能验证机制
- 🧹 实现了自动数据清理

### v1.0.0
- 🎉 初始版本发布
- 📈 基础数据爬取功能
- 📊 简单的数据分析
- 🎨 基础图表生成

## 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 📞 联系方式

- 项目主页：[GitHub Repository]
- 问题反馈：[Issues]
- 邮箱：weather-crawler@example.com

## 🙏 致谢

感谢以下开源项目的支持：
- [Flask](https://flask.palletsprojects.com/) - Web框架
- [Pandas](https://pandas.pydata.org/) - 数据处理
- [Matplotlib](https://matplotlib.org/) - 数据可视化
- [Requests](https://requests.readthedocs.io/) - HTTP请求
- [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/) - HTML解析