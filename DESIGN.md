# DESIGN.md — 前端设计规范

> 适用项目：文章词频分析与词云可视化（Streamlit Web 应用）
> 本文件是本项目所有页面/组件的唯一设计依据；新建或修改前端页面前必须先读本文件与 `design/tokens.json`。

## 1. 项目定位与选型结论

| 维度 | 现状 |
| --- | --- |
| 产品定位 | 课程作业 · 内部数据看板：URL 抓取 → 分词统计 → 词云与排名可视化 |
| 目标用户 | 学生与任课老师，中文界面；桌面浏览器为主，移动端兼容次要 |
| 技术栈 | Python 3.12 + Streamlit 1.69 + pyecharts 2.1 + 注入 CSS；**无 React/Vue 框架** |
| 内容形态 | 指标卡、筛选侧边栏、图表、排名表格、辅助说明 |

**选型：以 Ant Design 5 体系为基准**，并吸收其余 5 套规范中与本项目匹配的规则。

| 规范 | 栅格 | 间距基线 | 断点 | 圆角 | 结论 |
| --- | --- | --- | --- | --- | --- |
| **Ant Design 5** | 24 列 | 8pt（16+8n gutter） | xs<576 / sm≥576 / md≥768 / lg≥992 / xl≥1200 / xxl≥1600 | 2/4/6/8 | **基准体系**：中文原生、企业看板范式、与侧边栏+卡片+表格形态一致 |
| Material 3 | 12 列 | 4dp | compact<600 / medium 600–839 / expanded≥840 | 四档 | 采用其断点分组思路与层级留白 |
| Carbon | 12 列 | 2/4/8 倍增 | 五档 | 0/2/4 | 采用其间距刻度（与 8pt 基线取并集）与“留白即层级”原则 |
| Fluent 2 | 12 列 | 4px（含 2/6 图标对齐档） | <479 / <639 / <1023 / <1365 / ≥1366 | 4/8/12/16 | 采用邻近性分组、组件内 8/12 间距、对齐与 44px 触控目标 |
| Apple HIG | 3–9 列自适应 | 40pt 列间距 | size class（regular/compact） | 系统圆角 | 采用“自上而下按重要性排序、缩进表达层级、多尺寸预览”原则 |
| Primer React | 12 列 | 4/8pt | <544 / 544–767 / 768–1007 / 1008–1279 / ≥1280 | 6 | 基线参考（仓库页被合规拦截，未直读其页面，仅取公开基线值） |

## 2. 栅格布局

- **24 列栅格**：主内容区按 24 列划分；一行内卡片优先等分（4 列 → 每列 6 格，3 列 → 8 格）。
- **gutter**：桌面 16px（取值必须为 `16 + 8n`：16 / 24 / 32 / 40）；窄屏降为 8px。
- **层级结构**：侧边栏（初始收起为抽屉，左上角可展开，展开后宽约 280px）+ 主内容区；主内容自上而下为 标题区 → 指标卡行 → 图表区 → 排名表/辅助区。
- **对齐**：内容元素只允许挂在栅格单元上，禁止手动边距把元素推出栅格；同组元素左右边缘对齐。

## 3. 间距刻度（8pt 基线）

所有 margin / padding / gap / gutter 只能取下列刻度值；图标对齐允许 2px/6px 例外。

| Token | px | 典型用途 |
| --- | --- | --- |
| `space-0` | 0 | 清零 |
| `space-2` | 2 | 图标与文字微调 |
| `space-4` | 4 | 控件内紧凑间距 |
| `space-8` | 8 | 组件内间距、同组控件间距 |
| `space-12` | 12 | 卡片内边距（纵向）、标签间距 |
| `space-16` | 16 | 卡片内边距（横向）、区块内间距 |
| `space-20` | 20 | 标题与正文间距 |
| `space-24` | 24 | 区块之间 |
| `space-32` | 32 | 主要分区之间 |
| `space-40` | 40 | 页面大留白 |
| `space-48` | 48 | 页面上下外边距 |
| `space-64` | 64 | 大屏分区留白 |
| `space-80` | 80 | 超大屏主留白 |

**禁止**出现 5、6、7、9、10、11、13、14、15、18、22、26、28、30、36、44 等非刻度值。

## 4. 组件对齐

- 正文、标签、表格一律**左对齐**；图标与文字在同一行内**垂直居中**；按钮内文字水平居中。
- 卡片内统一内边距：纵向 12px、横向 16px；卡片之间 gutter 16px。
- 表单/控件组内：控件间距 8px；标签与控件间距 8px；同组控件基线对齐。
- 触控目标最小高度 **44px**（Fluent 2），移动端控件不得被压缩到 36px 以下。
- 图表标题、副标题与图表主体左对齐，禁止居中散落；图表内坐标轴标签不与标题重叠。

## 5. 视觉层级

自上而下四级，通过字号、字重、颜色、留白共同区分：

| 层级 | 字号 Token | 字重 | 颜色 | 周边留白 |
| --- | --- | --- | --- | --- |
| L1 页面标题 | `typography-title` 36 | 700 | `color-text` | 上下 32 / 48 |
| L2 区块标题 | `typography-xl` 24 | 600 | `color-text` | 上下 24 |
| L3 卡片/指标 | `typography-md` 16 / `lg` 20 | 500–600 | `color-text` | 组内 8–12 |
| L4 正文/标签 | `typography-base` 14 / `sm` 13 | 400 | `color-textSecondary` | 组内 8 |
| L5 辅助说明 | `typography-xs` 12 | 400 | `color-textTertiary` | 4–8 |

- 越重要的元素周围留白越大（Carbon / Fluent 2：留白本身就是层级信号）。
- 缩进只用于表达从属关系，不得用于装饰性对齐。
- 一屏内 L1/L2 标题各只出现一次；避免同时出现多个加粗大标题。

## 6. 留白原则

- **邻近即相关**：间距小的元素视为同一组；组间间距必须大于组内间距。
- 分组优先用留白，少用分割线；确需分隔线时用 `color-borderLight`。
- 整页允许局部信息密集，但不得整屏拥挤；任何方向都要留出呼吸空间。
- 大屏留白可逐级放大到 32/48/64，不得在小屏照搬大间距导致横向溢出。

## 7. 响应式断点规则

| 断点 | 宽度 | 布局行为 |
| --- | --- | --- |
| `xs` | < 576px（手机） | 单列堆叠；指标卡 1 列；gutter 8px；侧边栏收起为抽屉；标题字号取 30px；字号最小不低于 12px |
| `sm` | 576–767px（大屏手机/小平板） | 指标卡 2 列；图表全宽；gutter 8–16 |
| `md` | 768–991px（平板） | 指标卡 2 列；侧边栏抽屉 + 主内容；表格与辅助区上下堆叠 |
| `lg` | 992–1199px（小桌面） | 指标卡 3–4 列；gutter 16 |
| `xl` | 1200–1599px（桌面） | 按 24 列满排；gutter 16；指标卡 4 列 |
| `xxl` | ≥1600px（大屏） | 内容最大宽度约束，间距可取 24/32 |

- 窄屏首先触发**纵向堆叠**，再考虑缩小字号；禁止靠横向滚动适配小屏。
- 断点切换只允许在间距刻度上跳档（如 gutter 16 → 8），不得出现中间值。

## 8. Design Tokens

完整机器可读定义见 [`design/tokens.json`](design/tokens.json)，CSS 变量与其一一对应：

- 间距：`--space-0/2/4/8/12/16/20/24/32/40/48/64/80`
- 圆角：`--radius-xs/sm/md/lg/pill`
- 字号：`--typography-xs/sm/base/md/lg/xl/xxl/title`
- 颜色：`--color-primary/primaryHover/primaryActive/text/textSecondary/textTertiary/border/borderLight/bg/bgMuted/bgSidebar/success/warning/danger`

**硬性约束：禁止在代码里手写未入表的间距、圆角、字号、组件尺寸；确需新值时先回填 `tokens.json` 并同步本文件。**

## 9. 视觉检查流程（每次新建/修改前端页面必须执行）

1. **读规范**：先读本文件与 `design/tokens.json`，确认所在层级、栅格、间距档位后再写样式。
2. **实现**：样式值引用 token 名称；新组件沿用既有卡片/按钮/表格范式。
3. **渲染取证**：启动应用，运行 `frontend-design` Skill 的校验脚本，在 1440px（桌面）、768px（平板）、390px（手机）三档视口截图归档到 `screenshots/design-check/`。
4. **逐项检查**：
   - 对齐：边缘是否对齐栅格、图标文字是否居中、标签控件是否左对齐；
   - 留白：组内 < 组间，间距是否全部落在刻度内，有无非刻度值；
   - 层级：标题/正文/说明是否符合第 5 节字号字重颜色；
   - 适配：窄屏是否单列堆叠、有无横向溢出、触控目标是否 ≥44px；
   - 冲突：颜色、圆角、字号是否混用了其他体系（如 Material 3dp 命名、Carbon 大圆角）。
5. **修正闭环**：发现问题 → 按 token 修改 → 重新渲染截图复验，直到三档全部通过；截图与结论一并保留。

## 10. 与技术栈的映射

| 设计规范 | 本项目落地方式 |
| --- | --- |
| 24 列栅格 | Streamlit `st.columns` 等分（4 列 → 每列 6 格）；指标卡行 4 列，窄屏自动换行 |
| 间距刻度 | 注入 CSS 的 margin/padding/gap 全部取 `--space-*` 变量；`st.metric` 卡片内边距 12/16 |
| 组件圆角 | 卡片 `--radius-md`（8px）；标签胶囊 `--radius-pill`；按钮/输入框 `--radius-sm`（6px） |
| 图表配色 | pyecharts 调色板取 `--color-*` 系列，不另造高饱和杂色 |
| 断点行为 | 依赖 Streamlit 自适应列；注入 CSS 媒体查询在 <576px 收窄内边距与字号 |

## 11. 规范来源

- Ant Design Grid: https://ant.design/components/grid/
- Material 3 Layout: https://m3.material.io/foundations/layout/canonical-examples/overview
- Fluent 2 Layout: https://fluent2.microsoft.design/layout
- Carbon Spacing: https://carbondesignsystem.com/building-blocks/foundations/spacing/overview
- Apple HIG Layout: https://developer.apple.com/design/human-interface-guidelines/layout
- Primer React: https://github.com/primer/react （页面拦截，基线值为公开参考）
