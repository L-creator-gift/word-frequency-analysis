# 文章词频分析与词云可视化系统

课程作业：基于 **Streamlit + jieba + pyecharts** 的文本分析 Web 应用，输入公开文章链接即可自动抓取正文、分词统计词频，并输出词云、柱状图、饼图、雷达图、漏斗图等 10 类可视化结果。

## 功能

1. 输入文章 URL，`requests` 抓取网页，BeautifulSoup + lxml 三级策略抽取正文
2. jieba 精确模式分词，过滤停用词、标点、数字、过短词，`Counter` 统计词频
3. 词云图（echarts-wordcloud，字号随词频变化，支持 6 种形状）
4. 侧边栏单选 10 种图表：词云图 / 横向柱状图 / 折线图 / 面积图 / 饼图 / 玫瑰图 / 散点图 / 雷达图 / 漏斗图 / 矩形树图
5. 交互筛选：词频下限、Top-N 词数、最短词长、配色方案
6. 词频 Top20 表格（进度条 + 占比 + 累计占比）、Top3 卡片、Top8 迷你条形图、CSV 导出
7. 断网或抓取失败时，可打开右上角「示例文本」开关，用内置示例离线演示

## 目录结构

```
.
├── app.py                  # Streamlit 主程序（页面、样式、全部交互逻辑）
├── requirements.txt        # 依赖清单
├── DESIGN.md               # 前端设计规范
├── 部署手册.md              # 托管与 Cloud 部署步骤、截图清单、短视频脚本
└── design/
    └── tokens.json         # 统一设计 Token（间距/圆角/字号/配色/断点）
```

## 本地运行

```bash
pip install -r requirements.txt
streamlit run app.py
```

浏览器打开终端提示的地址（默认 http://localhost:8501 ）。

## 依赖说明

| 包 | 用途 |
| --- | --- |
| streamlit | Web 页面与交互框架 |
| pyecharts | 各类图表生成 |
| jieba | 中文分词 |
| requests | 网页抓取 |
| beautifulsoup4 + lxml | 正文解析 |
| pandas | 词频表格与数据整理 |

## 部署到 Streamlit Community Cloud（公网访问）

> Streamlit Cloud 只支持连接 **GitHub** 仓库；Gitee 不能直接接入 Cloud，仅可作为镜像。

1. 在 GitHub 新建一个 **Public** 仓库，把本项目代码推送到仓库**根目录**（保证 `app.py`、`requirements.txt` 在根目录）
2. 打开 https://share.streamlit.io ，用 GitHub 账号登录并授权
3. 点 **New app** → 选择刚才的仓库、分支 `main`、Main file path 填 `app.py`
4. 点 **Deploy**，等待 1–3 分钟，得到形如 `https://<应用名>.streamlit.app` 的公开链接
5. 用无痕窗口打开链接，确认页面、图表和表格正常加载

## 说明

- 词云与图表由浏览器端 echarts 渲染，依赖通过 CDN 加载；本地运行时可自动缓存到 `.chart_assets/`
- 默认示例链接为阮一峰《科技爱好者周刊》第 238 期，可在输入框替换为任意公开文章
