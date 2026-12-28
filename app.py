# -*- coding: utf-8 -*-
"""
文章词频分析与可视化系统
================================================================
功能：
  1. 文本输入框输入文章 URL，requests 抓取网页并解析正文
  2. jieba 分词 + 停用词过滤 + 词频统计
  3. pyecharts 绘制词云图（echarts-wordcloud）
  4. st.sidebar 图形筛选：10 种图表类型（词云/横向柱状/折线/面积/
     饼图/玫瑰/散点/雷达/漏斗/矩形树图）
  5. 交互式低频词过滤（词频下限滑块、Top-N 滑块、最短词长）
  6. 词频排名前 20 词汇表格（可调 Top-N，支持导出 CSV）

运行：streamlit run app.py
依赖：streamlit pyecharts jieba requests beautifulsoup4 lxml pandas
"""

import json
import re
from collections import Counter
from pathlib import Path

import jieba
import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components
from bs4 import BeautifulSoup
from pyecharts import options as opts
from pyecharts.charts import Bar, Funnel, Line, Pie, Radar, Scatter, TreeMap, WordCloud

# ----------------------------------------------------------------------------
# 页面基础配置
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="文章词频分析与词云可视化",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        :root {
            --space-0: 0; --space-2: 2px; --space-4: 4px; --space-8: 8px;
            --space-12: 12px; --space-16: 16px; --space-20: 20px; --space-24: 24px;
            --space-32: 32px; --space-40: 40px; --space-48: 48px; --space-64: 64px; --space-80: 80px;
            --radius-sm: 6px; --radius-md: 8px; --radius-lg: 12px; --radius-pill: 999px;
            --color-text: #1f2b50; --color-text-secondary: #5a6480; --color-text-tertiary: #7c86a2;
            --color-border: #e2e8ff; --color-border-light: #eef2ff;
            --color-bg: #ffffff; --color-bg-muted: #f6f8ff; --color-bg-sidebar: #fbfcff;
            --color-primary: #1677ff; --color-primary-active: #0958d9;
        }
        .block-container {padding-top: var(--space-32); padding-bottom: var(--space-48);}
        h1 {font-size: 36px !important; font-weight: 700; letter-spacing: .5px; color: var(--color-text);}
        div[data-testid="stMetric"] {
            background: linear-gradient(135deg, var(--color-bg-muted) 0%, var(--color-border-light) 100%);
            border: 1px solid var(--color-border); border-radius: var(--radius-lg);
            padding: var(--space-12) var(--space-16);
        }
        div[data-testid="stMetricLabel"] p {font-size: 13px; color: var(--color-text-secondary);}
        section[data-testid="stSidebar"] {background: var(--color-bg-sidebar);}
        .word-card {
            display:inline-block; margin: var(--space-4) var(--space-8) var(--space-4) 0; padding: var(--space-4) var(--space-12);
            border-radius: var(--radius-pill); background: var(--color-border-light); color: var(--color-primary-active);
            font-size: 14px; font-weight: 600;
        }
        @media (max-width: 991px) {
            div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetric"]) {flex-wrap: wrap; row-gap: var(--space-16);}
            div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetric"]) > div {flex: 1 1 46% !important; max-width: 50% !important;}
            div[data-testid="stHorizontalBlock"]:has(div[data-testid="stDataFrame"]) {flex-wrap: wrap; row-gap: var(--space-16);}
            div[data-testid="stHorizontalBlock"]:has(div[data-testid="stDataFrame"]) > div {flex: 1 1 100% !important; max-width: 100% !important;}
        }
        @media (max-width: 575px) {
            h1 {font-size: 30px !important;}
            div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetric"]) > div {flex: 1 1 100% !important; max-width: 100% !important;}
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# 常量：停用词 / 配色 / 图表类型
# ----------------------------------------------------------------------------
STOPWORDS = set(
    """
    的 了 在 是 我 有 和 就 不 人 都 一 一个 上 也 很 到 说 要 去 你 会 着 没有 看 好 自己 这
    那 他 她 它 我们 你们 他们 她们 它们 这个 那个 这些 那些 这样 那样 什么 怎么 为什么
    因为 所以 但是 而且 如果 虽然 然后 于是 并且 或者 还是 不是 就是 可以 可能 应该 需要
    以及 对于 关于 由于 通过 根据 按照 为了 除了 即使 然而 因此 从此 其中 其他 另外 一般
    一些 一样 一起 一直 已经 曾经 正在 现在 目前 今天 昨天 明天 今年 去年 明年 时候 时间
    方面 问题 情况 工作 进行 表示 认为 发现 指出 介绍 相关 有关 方面 主要 重要 非常 更加
    比较 十分 特别 其实 真的 确实 当然 也许 大概 左右 之后 之前 以上 以下 之间 之中 里面
    外面 上面 下面 前面 后面 东西 事情 地方 人们 大家 各位 记者 报道 编辑 来源 责任编辑
    点击 查看 原文 链接 分享 收藏 评论 阅读 更多 详情 请 您 该 各 每 某 另 并 则 却 才 又
    再 还 只 更 最 太 挺 蛮 稍微 有点 稍微 及 其 此 彼 何 谁 哪 咱 俩 仨 咋 啥 咦 哦 啊
    the a an and or of to in on at for with is are was were be been being this that these
    those it its as by from not no but if then than so such can could would should will
    may might must have has had do does did we you they he she i me my our your their
    如何 不过 很多 是不是 那么 这种 那种 这里 那里 本文 本期 上述 如下 以下 例如 比如 其实
    只是 而且 或者 但是 如果 可能 应该 需要 通过 进行 表示 认为 指出 一些 什么 怎么 为什么
    时候 以及 就是 还是 不是 引用 部分 内容 方式 过程 结果 作用 意义 影响 大家 一定 十分
    """.split()
)

# 中文单字虚词（粗过滤，配合最短词长使用）
SINGLE_CHAR_NOISE = set("的了着过是在和与及或也就都很更最不没我你他她它这那有一上下来去到说要想会能可又把被让给对向从以为")

PALETTES = {
    "马卡龙（清新）": ["#5B8FF9", "#5AD8A6", "#5D7092", "#F6BD16", "#6F5EF9",
                       "#6DC8EC", "#945FB9", "#FF9845", "#1E9493", "#FF99C3"],
    "科技蓝（商务）": ["#1B4F9C", "#2E7BD6", "#3FA9F5", "#63C7FF", "#8AD8FF",
                       "#0F3D75", "#57A0D3", "#79C1E8", "#A6D8F0", "#CBE9FA"],
    "暖阳橙（活力）": ["#FF6B35", "#FF8C42", "#FFA94D", "#FFC15E", "#FFD97D",
                       "#E8501F", "#F4703A", "#F89356", "#FBB472", "#FDD3A0"],
    "森野绿（自然）": ["#2E7D32", "#43A047", "#66BB6A", "#8BC34A", "#AED581",
                       "#1B5E20", "#4CAF50", "#81C784", "#A5D6A7", "#C8E6C9"],
    "莓果紫（梦幻）": ["#6A3D9A", "#8E5BC4", "#A97BD6", "#C39BE3", "#7E57C2",
                       "#5E35B1", "#9575CD", "#B39DDB", "#D1C4E9", "#4527A0"],
}

CHART_TYPES = [
    "词云图",
    "横向柱状图",
    "折线图",
    "面积图",
    "饼图",
    "玫瑰图",
    "散点图",
    "雷达图",
    "漏斗图",
    "矩形树图",
]

SHAPES = {
    "圆形 circle": "circle",
    "心形 cardioid": "cardioid",
    "菱形 diamond": "diamond",
    "三角形 triangle-forward": "triangle-forward",
    "五边形 pentagon": "pentagon",
    "星形 star": "star",
}

SAMPLE_TEXT = """
人工智能正在深刻改变软件工程的实践方式。从需求分析、系统设计到编码实现与测试运维，
大模型逐渐成为开发者日常工作中不可或缺的协作伙伴。在需求阶段，工程师可以用自然语言
描述业务场景，模型帮助梳理用例、识别边界条件，并生成初步的领域模型。在设计阶段，
模型能够根据约束条件给出架构方案与接口定义，帮助团队快速评估技术选型。编码阶段，
代码补全与代码生成显著提升了开发效率，开发者把更多精力放在代码审查、逻辑验证与
工程质量上。测试阶段，自动化测试用例生成与缺陷定位让回归测试的成本明显下降。
与此同时，软件质量与数据安全依然是核心挑战。模型输出的不确定性要求团队建立严格的
代码审查机制，任何自动生成的代码都必须经过人工确认才能进入主干分支。数据隐私保护
同样重要，企业需要在本地化部署与云端服务之间做出权衡。可以预见，未来的软件工程师
需要同时具备业务理解能力、架构设计能力与提示工程能力，才能在人机协作的开发模式中
保持竞争力。软件工程教育也应当随之调整，把工程实践、质量意识与团队协作放在更加
突出的位置，帮助学生在真实的项目场景中理解技术背后的原理与边界。
"""

APP_DIR = Path(__file__).parent
ASSET_DIR = APP_DIR / ".chart_assets"

ECHARTS_JS_URLS = [
    "https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js",
    "https://unpkg.com/echarts@5/dist/echarts.min.js",
    "https://cdnjs.cloudflare.com/ajax/libs/echarts/5.4.3/echarts.min.js",
]
WORDCLOUD_JS_URLS = [
    "https://cdn.jsdelivr.net/npm/echarts-wordcloud@2/dist/echarts-wordcloud.min.js",
    "https://unpkg.com/echarts-wordcloud@2/dist/echarts-wordcloud.min.js",
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0 Safari/537.36"
    ),
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


# ----------------------------------------------------------------------------
# 一、文本抓取与正文解析
# ----------------------------------------------------------------------------
def _download_js(name: str, urls: list) -> str:
    """把 echarts 依赖 JS 缓存到本地；缓存不可写或网络失败时回退 CDN。"""
    path = ASSET_DIR / name
    if path.exists() and path.stat().st_size > 1000:
        return path.read_text(encoding="utf-8", errors="ignore")
    for url in urls:
        try:
            resp = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
            if resp.status_code == 200 and len(resp.content) > 1000:
                try:
                    ASSET_DIR.mkdir(parents=True, exist_ok=True)
                    path.write_text(resp.text, encoding="utf-8")
                except Exception:
                    pass
                return resp.text
        except Exception:
            continue
    return ""


def _chinese_len(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fa5]", text))


def _normalize(text: str) -> str:
    text = text.replace("\u3000", " ").replace("\xa0", " ")
    lines = [ln.strip() for ln in re.split(r"[\r\n]+", text)]
    lines = [ln for ln in lines if len(ln) > 1]
    return "\n".join(lines)


def extract_main_text(html: str):
    """从 HTML 中抽取标题与正文，优先段落聚合，其次正文容器，最后全页文本。"""
    soup = BeautifulSoup(html, "lxml")
    for tag in soup([
        "script", "style", "noscript", "iframe", "svg", "form", "button",
        "nav", "header", "footer", "aside", "figure", "figcaption", "select",
    ]):
        tag.decompose()

    title = ""
    if soup.title and soup.title.string:
        title = soup.title.string.strip()
    h1 = soup.find("h1")
    if h1 and len(h1.get_text(strip=True)) > 4:
        title = h1.get_text(strip=True)

    # 1) 段落聚合：多数新闻/博客页面的正文都在 <p> 里
    paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
    paragraphs = [p for p in paragraphs if len(p) >= 12]
    p_text = "\n".join(paragraphs)
    if _chinese_len(p_text) >= 200 or len(p_text) >= 600:
        return title, _normalize(p_text)

    # 2) 常见正文容器
    for selector in [
        "article", "div.article", "div.article-content", "div#article",
        "div#content", "div.content", "div.main-content", "div.post-content",
        "div.rich_media_content", "div#js_content", "main", "section.content",
    ]:
        node = soup.select_one(selector)
        if node:
            text = node.get_text("\n", strip=True)
            if _chinese_len(text) >= 150 or len(text) >= 500:
                return title, _normalize(text)

    # 3) 兜底：整页文本
    body = soup.body or soup
    return title, _normalize(body.get_text("\n", strip=True))


@st.cache_data(show_spinner=False, ttl=1800)
def fetch_article(url: str):
    """抓取网页并返回 (标题, 正文)。异常向上抛出由界面统一提示。"""
    resp = requests.get(url, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    raw = resp.content
    encoding = resp.apparent_encoding or resp.encoding or "utf-8"
    try:
        html = raw.decode(encoding, errors="ignore")
    except LookupError:
        html = raw.decode("utf-8", errors="ignore")
    if not html.strip():
        raise ValueError("网页内容为空")
    return extract_main_text(html)


# ----------------------------------------------------------------------------
# 二、分词与词频统计
# ----------------------------------------------------------------------------
TOKEN_RE = re.compile(r"^[\u4e00-\u9fa5A-Za-z][\u4e00-\u9fa5A-Za-z0-9\+\#\.\-]*$")


def tokenize(text: str, min_len: int = 2, extra_stop: set = None):
    """jieba 精确模式分词，过滤标点、数字、停用词与过短词。"""
    extra_stop = extra_stop or set()
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+", " ", text)
    tokens = []
    for word in jieba.cut(text, cut_all=False):
        word = word.strip()
        if not word or not TOKEN_RE.match(word):
            continue
        low = word.lower()
        if low in STOPWORDS or word in STOPWORDS or low in extra_stop:
            continue
        if len(word) < min_len:
            continue
        if len(word) == 1 and word in SINGLE_CHAR_NOISE:
            continue
        if re.fullmatch(r"[A-Za-z]{1,2}", word) and low not in {"ai", "ui", "it", "vr", "ar"}:
            continue
        tokens.append(low if word.isascii() else word)
    return tokens


@st.cache_data(show_spinner=False)
def count_words(text: str, min_len: int):
    tokens = tokenize(text, min_len)
    counter = Counter(tokens)
    return dict(counter), len(tokens)


# ----------------------------------------------------------------------------
# 三、pyecharts 图表构建
# ----------------------------------------------------------------------------
def _base(c_type, title, subtitle="", height=520, palette=None):
    init = opts.InitOpts(width="100%", height=f"{height}px", bg_color="#FFFFFF")
    chart = c_type(init_opts=init)
    if palette:
        chart.set_colors(palette)
    chart.set_global_opts(
        title_opts=opts.TitleOpts(
            title=title, subtitle=subtitle, pos_left="2%", pos_top="2%",
            title_textstyle_opts=opts.TextStyleOpts(font_size=20, font_weight="bold", color="#1f2b50"),
            subtitle_textstyle_opts=opts.TextStyleOpts(font_size=12, color="#7c86a2"),
        ),
        legend_opts=opts.LegendOpts(is_show=False),
    )
    return chart


def _dump(chart):
    """导出 echarts 配置，并统一关闭图例（单系列图表无需图例）。"""
    option = json.loads(chart.dump_options())
    option["legend"] = {"show": False}
    return option


def make_wordcloud(words, freqs, palette, shape, height, title):
    data = list(zip(words, freqs))
    chart = WordCloud(init_opts=opts.InitOpts(width="100%", height=f"{height}px", bg_color="#FFFFFF"))
    chart.add(
        series_name="词频",
        data_pair=data,
        shape=shape,
        word_gap=6,
        word_size_range=[14, 92],
        rotate_step=45,
    )
    chart.set_global_opts(
        title_opts=opts.TitleOpts(
            title=title, subtitle="字号越大表示出现次数越多", pos_left="2%", pos_top="2%",
            title_textstyle_opts=opts.TextStyleOpts(font_size=20, font_weight="bold", color="#1f2b50"),
            subtitle_textstyle_opts=opts.TextStyleOpts(font_size=12, color="#7c86a2"),
        ),
        tooltip_opts=opts.TooltipOpts(is_show=True, formatter="{b}：{c} 次"),
    )
    option = json.loads(chart.dump_options())
    option["series"][0]["gridSize"] = 8          # 修正 pyecharts 输出的 girdSize 拼写
    # 为每个词指定颜色，保证词云色彩丰富（仍由 pyecharts 生成配置结构）
    for idx, item in enumerate(option["series"][0]["data"]):
        item["textStyle"] = {"color": palette[idx % len(palette)]}
    return option


def make_chart(chart_type, words, freqs, palette, show_value, height, title):
    if chart_type == "横向柱状图":
        chart = _base(Bar, title, "按词频降序排列", height, palette)
        chart.add_xaxis(words[::-1])
        chart.add_yaxis(
            "词频", freqs[::-1], category_gap="45%",
            label_opts=opts.LabelOpts(is_show=show_value, position="right", color="#5a6480"),
        )
        chart.reversal_axis()
        chart.set_global_opts(
            xaxis_opts=opts.AxisOpts(name="出现次数", splitline_opts=opts.SplitLineOpts(is_show=True, linestyle_opts=opts.LineStyleOpts(opacity=.4))),
            yaxis_opts=opts.AxisOpts(name="", axislabel_opts=opts.LabelOpts(font_size=12)),
            title_opts=opts.TitleOpts(title=title, subtitle="按词频降序排列", pos_left="2%", pos_top="2%",
                                      title_textstyle_opts=opts.TextStyleOpts(font_size=20, font_weight="bold", color="#1f2b50"),
                                      subtitle_textstyle_opts=opts.TextStyleOpts(font_size=12, color="#7c86a2")),
            legend_opts=opts.LegendOpts(is_show=False),
        )
        option = _dump(chart)
        option["grid"] = {"left": "9%", "right": "7%", "top": 96, "bottom": 64}
        return option

    if chart_type in ("折线图", "面积图"):
        chart = _base(Line, title, "词频随排名变化趋势", height, palette)
        chart.add_xaxis(words)
        chart.add_yaxis(
            "词频", freqs, is_smooth=True, symbol_size=7,
            label_opts=opts.LabelOpts(is_show=show_value, position="top", font_size=10),
        )
        series_opts = {}
        if chart_type == "面积图":
            series_opts["areastyle_opts"] = opts.AreaStyleOpts(opacity=.35)
        chart.set_series_opts(**series_opts)
        chart.set_global_opts(
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45, font_size=12)),
            yaxis_opts=opts.AxisOpts(name="", splitline_opts=opts.SplitLineOpts(is_show=True, linestyle_opts=opts.LineStyleOpts(opacity=.4))),
            title_opts=opts.TitleOpts(title=title, subtitle="词频随排名变化趋势", pos_left="2%", pos_top="2%",
                                      title_textstyle_opts=opts.TextStyleOpts(font_size=20, font_weight="bold", color="#1f2b50"),
                                      subtitle_textstyle_opts=opts.TextStyleOpts(font_size=12, color="#7c86a2")),
            legend_opts=opts.LegendOpts(is_show=False),
        )
        return _dump(chart)

    if chart_type in ("饼图", "玫瑰图"):
        pairs = list(zip(words, freqs))
        if len(pairs) > 12:                                  # 长尾合并为「其他」，避免标签拥挤
            pairs = pairs[:11] + [(f"其他({len(pairs) - 11}词)", sum(f for _, f in pairs[11:]))]
        chart = _base(Pie, title, "各词汇词频占比", height, palette)
        chart.add(
            series_name="词频", data_pair=pairs,
            radius=["34%", "70%"] if chart_type == "饼图" else ["16%", "74%"],
            center=["50%", "55%"],
            rosetype="radius" if chart_type == "玫瑰图" else None,
            label_opts=opts.LabelOpts(is_show=show_value, formatter="{b}\n{d}%", font_size=12),
            label_line_opts=opts.PieLabelLineOpts(length=12, length_2=10),
        )
        chart.set_global_opts(
            tooltip_opts=opts.TooltipOpts(formatter="{b}：{c} 次（{d}%）"),
        )
        return _dump(chart)

    if chart_type == "散点图":
        chart = _base(Scatter, title, "每个点代表一个词汇，越高表示越高频", height, palette)
        chart.add_xaxis(words)
        chart.add_yaxis(
            "词频", freqs, symbol_size=13,
            label_opts=opts.LabelOpts(is_show=show_value, position="top", font_size=10),
        )
        chart.set_global_opts(
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45, font_size=12)),
            yaxis_opts=opts.AxisOpts(name="", splitline_opts=opts.SplitLineOpts(is_show=True, linestyle_opts=opts.LineStyleOpts(opacity=.4))),
            tooltip_opts=opts.TooltipOpts(formatter="{b}：{c} 次"),
            title_opts=opts.TitleOpts(title=title, subtitle="每个点代表一个词汇，越高表示越高频", pos_left="2%", pos_top="2%",
                                      title_textstyle_opts=opts.TextStyleOpts(font_size=20, font_weight="bold", color="#1f2b50"),
                                      subtitle_textstyle_opts=opts.TextStyleOpts(font_size=12, color="#7c86a2")),
            legend_opts=opts.LegendOpts(is_show=False),
        )
        return _dump(chart)

    if chart_type == "雷达图":
        top = list(zip(words, freqs))[:6]
        schema = [opts.RadarIndicatorItem(name=w, max_=max(f for _, f in top) * 1.15) for w, f in top]
        chart = Radar(init_opts=opts.InitOpts(width="100%", height=f"{height}px", bg_color="#FFFFFF"))
        chart.add_schema(
            schema=schema, shape="polygon", splitarea_opt=opts.SplitAreaOpts(is_show=True, areastyle_opts=opts.AreaStyleOpts(opacity=.12)),
            textstyle_opts=opts.TextStyleOpts(font_size=12, color="#5a6480"),
        )
        chart.add(
            "词频", [[f for _, f in top]], color=palette[0],
            areastyle_opts=opts.AreaStyleOpts(opacity=.3),
            label_opts=opts.LabelOpts(is_show=True, color="#5a6480"),
        )
        chart.set_global_opts(
            title_opts=opts.TitleOpts(title=title, subtitle="Top6 高频词的多维对比", pos_left="2%", pos_top="2%",
                                      title_textstyle_opts=opts.TextStyleOpts(font_size=20, font_weight="bold", color="#1f2b50"),
                                      subtitle_textstyle_opts=opts.TextStyleOpts(font_size=12, color="#7c86a2")),
            legend_opts=opts.LegendOpts(is_show=False),
        )
        return _dump(chart)

    if chart_type == "漏斗图":
        top = list(zip(words, freqs))[:10]
        chart = _base(Funnel, title, "Top10 词汇的频次衰减", height, palette)
        chart.add(
            series_name="词频", data_pair=top, sort_="descending", gap=4, min_size="38%", max_size="100%",
            label_opts=opts.LabelOpts(position="inside", formatter="{b}: {c}", font_size=12),
        )
        return _dump(chart)

    if chart_type == "矩形树图":
        top = list(zip(words, freqs))[:15]
        chart = _base(TreeMap, title, "面积大小对应词频高低", height, palette)
        chart.add(
            series_name="词频",
            data=[{"name": w, "value": c} for w, c in top],   # echarts 树图需要 name/value 对象
            leaf_depth=1,
            label_opts=opts.LabelOpts(position="inside", formatter="{b}\n{c}", font_size=12),
        )
        option = _dump(chart)
        option["series"][0]["breadcrumb"] = {"show": False}
        option["series"][0]["roam"] = False
        return option

    return {}


def render_chart(option: dict, height: int):
    """把 echarts 配置渲染进 Streamlit（离线内联 JS，避免 CDN 抖动）。"""
    echarts_js = _download_js("echarts.min.js", ECHARTS_JS_URLS)
    wc_js = _download_js("echarts-wordcloud.min.js", WORDCLOUD_JS_URLS)
    if echarts_js:
        head = f"<script>{echarts_js}</script><script>{wc_js}</script>"
    else:
        head = (
            '<script src="https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js"></script>'
            '<script src="https://cdn.jsdelivr.net/npm/echarts-wordcloud@2/dist/echarts-wordcloud.min.js"></script>'
        )
    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>html,body{{margin:0;padding:0;background:#fff;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;}}</style>
{head}
</head>
<body>
<div id="chart" style="width:100%;height:{height}px;"></div>
<script>
  var chart = echarts.init(document.getElementById('chart'), null, {{renderer: 'canvas'}});
  chart.setOption({json.dumps(option, ensure_ascii=False)});
  window.addEventListener('resize', function () {{ chart.resize(); }});
</script>
</body></html>"""
    components.html(html, height=height + 16, scrolling=False)


# ----------------------------------------------------------------------------
# 四、界面主体
# ----------------------------------------------------------------------------
st.title("📊 文章词频分析与词云可视化系统")
st.caption("URL 抓取 → 正文解析 → jieba 分词 → 词频统计 → pyecharts 可视化（Streamlit + pyecharts + jieba）")

DEFAULT_URL = "https://www.ruanyifeng.com/blog/2023/01/weekly-issue-238.html"

with st.container(border=True):
    c1, c2 = st.columns([5, 1], vertical_alignment="bottom")
    with c1:
        url = st.text_input(
            "文章 URL",
            value=DEFAULT_URL,
            placeholder="请输入文章链接，例如 https://www.people.com.cn/n1/2024/0101/c1-xxxx.html",
            help="支持新闻、博客、公众号文章等公开网页，自动抽取正文并过滤导航与广告",
        )
    with c2:
        use_sample = st.toggle(
            "示例文本", value=False, key="use_sample",
            help="离线演示：使用内置示例文章",
        )

# 抓取
title, text, err = "", "", None
if use_sample:
    title, text = "示例文章：人工智能与软件工程", SAMPLE_TEXT
else:
    if url.strip():
        with st.spinner("正在抓取网页并解析正文…"):
            try:
                title, text = fetch_article(url.strip())
            except Exception as exc:
                err = exc

if err is not None:
    st.error(
        f"抓取失败：{type(err).__name__} — {err}\n\n"
        "请检查 URL 是否可公开访问、网络是否连通，或点击下方按钮改用内置示例文本。"
    )
    st.button(
        "改用内置示例文本继续演示",
        on_click=lambda: st.session_state.update(use_sample=True),
    )
    st.stop()

if not text or len(text) < 30:
    st.warning("未解析到有效正文，请换一个文章链接，或开启「示例文本」演示。")
    st.stop()

# ----------------------------------------------------------------------------
# 侧边栏：图形筛选 + 低频词过滤
# ----------------------------------------------------------------------------
with st.sidebar:
    st.header("🎛️ 可视化控制台")

    chart_type = st.radio(
        "① 图表类型（单选）",
        CHART_TYPES,
        index=0,
        help="共 10 种图表：词云图 / 横向柱状图 / 折线图 / 面积图 / 饼图 / 玫瑰图 / 散点图 / 雷达图 / 漏斗图 / 矩形树图",
    )
    st.caption(f"当前已提供 {len(CHART_TYPES)} 种图形，满足 ≥7 种筛选要求")

    st.divider()
    st.subheader("② 低频词过滤")
    min_freq = st.slider(
        "词频下限（低于该值即过滤）",
        min_value=1, max_value=30, value=2, step=1,
        help="拖动滑块即可交互式过滤低频噪声词，图表与排名实时刷新",
    )
    top_n = st.slider("展示词数 Top-N", min_value=10, max_value=50, value=20, step=5,
                      help="默认展示词频排名前 20")

    st.divider()
    st.subheader("③ 分词与样式")
    min_len = st.radio("最短词长", options=[2, 1, 3], index=0, horizontal=True,
                       help="2 可过滤大部分单字噪声")
    palette_name = st.selectbox("配色方案", list(PALETTES.keys()), index=0)
    show_value = st.checkbox("显示数值标签", value=True)
    if chart_type == "词云图":
        shape_name = st.selectbox("词云形状", list(SHAPES.keys()), index=0)
        cloud_n = st.slider("词云展示词数", 30, 200, 120, step=10,
                            help="词云用于观感，词数越多铺满度越好；排名表仍按 Top-N 展示")
    else:
        shape_name = list(SHAPES.keys())[0]
        cloud_n = 120

    st.divider()
    st.caption("💡 提示：先抓取文章，再用滑块与下拉框筛选图形，图表会实时重绘。")

palette = PALETTES[palette_name]

# ----------------------------------------------------------------------------
# 分词与统计
# ----------------------------------------------------------------------------
counter, total_tokens = count_words(text, min_len)
if not counter:
    st.warning("分词结果为空，请调整「最短词长」或更换文章。")
    st.stop()

# 低频词过滤
filtered = {w: c for w, c in counter.items() if c >= min_freq}
ranked = sorted(filtered.items(), key=lambda x: (-x[1], x[0]))[:top_n]

if not ranked:
    st.warning(f"词频下限 {min_freq} 过高，已无词汇可展示，请调低该阈值。")
    st.stop()

words = [w for w, _ in ranked]
freqs = [c for _, c in ranked]

# 指标卡
m1, m2, m3, m4 = st.columns(4)
m1.metric("正文字符数", f"{len(text):,}")
m2.metric("有效词总数", f"{total_tokens:,}")
m3.metric("去重词汇数", f"{len(counter):,}")
m4.metric("过滤后词汇数", f"{len(filtered):,}")

with st.expander("📄 查看抓取到的正文（前 1200 字）", expanded=False):
    st.markdown(f"**标题：** {title or '（未解析到标题）'}")
    st.text_area("正文预览", text[:1200], height=220, label_visibility="collapsed")

# ----------------------------------------------------------------------------
# 图表区
# ----------------------------------------------------------------------------
st.subheader(f"可视化结果 · {chart_type}")
st.caption(
    f"图表类型：**{chart_type}**　|　词频下限：**{min_freq}**　|　展示：**Top {len(ranked)}**　|　配色：**{palette_name}**"
)

chart_height = 560 if chart_type in ("词云图", "横向柱状图") else 500
if chart_type == "词云图":
    cloud_pairs = sorted(filtered.items(), key=lambda x: (-x[1], x[0]))[:cloud_n]
    option = make_wordcloud(
        [w for w, _ in cloud_pairs], [c for _, c in cloud_pairs],
        palette, SHAPES[shape_name], chart_height, f"「{title[:24] or '文章'}」高频词云",
    )
else:
    option = make_chart(chart_type, words, freqs, palette, show_value, chart_height, f"「{title[:24] or '文章'}」词频统计")

render_chart(option, chart_height)

# ----------------------------------------------------------------------------
# 词频排名 Top20
# ----------------------------------------------------------------------------
st.subheader(f"🏆 词频排名前 {len(ranked)} 词汇")

total_freq = sum(filtered.values())
df = pd.DataFrame(
    {
        "排名": range(1, len(ranked) + 1),
        "词汇": words,
        "词频": freqs,
        "占比": [round(c / total_freq * 100, 2) for _, c in ranked],
        "累计占比": [round(sum(freqs[: i + 1]) / total_freq * 100, 2) for i in range(len(freqs))],
    }
)
c_left, c_right = st.columns([3, 2])
with c_left:
    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True,
        height=min(38 * len(df) + 46, 830),
        column_config={
            "排名": st.column_config.NumberColumn(width="small"),
            "词汇": st.column_config.TextColumn(width="medium"),
            "词频": st.column_config.ProgressColumn(
                "词频", format="%d 次", min_value=0, max_value=int(max(freqs))
            ),
            "占比": st.column_config.NumberColumn(format="%.2f%%"),
            "累计占比": st.column_config.NumberColumn(format="%.2f%%"),
        },
    )

with c_right:
    st.markdown("**Top 3 高频词**")
    badges = "".join(
        f'<span class="word-card">No.{i + 1} {w} · {c} 次</span>'
        for i, (w, c) in enumerate(ranked[:3])
    )
    st.markdown(badges, unsafe_allow_html=True)

    st.markdown("**词频分布概览（Top8）**")
    _mini = Bar(init_opts=opts.InitOpts(width="100%", height="300px", bg_color="#FFFFFF"))
    _mini.add_xaxis(words[:8][::-1])
    _mini.add_yaxis("词频", freqs[:8][::-1], category_gap="42%",
                    label_opts=opts.LabelOpts(is_show=True, position="right", font_size=12, color="#5a6480"))
    _mini.reversal_axis()
    _mini.set_colors([palette[0]])
    _opt = json.loads(_mini.dump_options())
    _opt["legend"] = {"show": False}
    _opt["grid"] = {"left": "24%", "right": "14%", "top": 14, "bottom": 26}
    render_chart(_opt, 300)

    st.download_button(
        "⬇️ 导出词频表 CSV",
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name="word_frequency.csv",
        mime="text/csv",
        use_container_width=True,
    )

st.divider()
st.caption(
    "课程作业 · 文本采集 / 分词统计 / 词云与排名可视化 / Sidebar 图形筛选 / 低频词交互过滤　"
    "|　技术栈：Streamlit + jieba + pyecharts + BeautifulSoup"
)
