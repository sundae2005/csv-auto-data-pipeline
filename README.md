# CSV自动化数据分析流水线工具
## 项目简介
基于Python构建模块化端到端CSV数据分析流水线，面向结构化数据集实现自动化加载、清洗、统计分析、可视化绘图、报表导出。
项目借助Cursor完成架构搭建、目录初始化开发；采用分层解耦设计，易于扩展新的数据清洗规则与可视化类型。

## 核心功能
1. 自动扫描`data/raw`目录，批量加载CSV文件
2. 数据自动化清洗：重复值删除、缺失值处理、IQR算法异常值识别标记
3. 数据集描述性统计、数值特征分布分析
4. 批量生成直方图、相关性热力图等可视化图表
5. 导出清洗数据集与综合统计Excel报告
6. 全流程分级日志记录，内置基础异常容错机制

## 项目目录结构
demo_project/
├── main.py                     # 程序入口，驱动批量处理流水线
├── requirements.txt            # 项目依赖清单
├── README.md                   # 项目文档
├── csv_analyzer/               # 核心业务包
│   ├── config.py               # 全局常量、路径配置
│   ├── logging_setup.py       # 日志初始化配置
│   ├── pipeline.py             # 数据处理主流水线
│   ├── io/                     # 文件读写模块
│   ├── cleaning/               # 数据清洗模块
│   ├── analysis/               # 统计分析模块
│   ├── visualization/          # 可视化绘图模块
│   └── export/                 # 报表导出模块
├── data/raw/                   # 原始CSV数据存放目录
├── output/plots/               # 生成可视化图表输出目录
├── output/reports/             # Excel清洗报告输出目录
├── logs/                       # 运行日志目录
└── tests/                      # 单元测试代码

## 环境部署
安装依赖库：
```bash
pip install -r requirements.txt