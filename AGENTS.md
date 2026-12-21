# AGENTS.md — 给 AI 维护者的说明

本仓库是「**单文件产物 + 可维护源码**」的静态导航站。`index.html` 是唯一交付物，`src/` 是唯一事实来源，`scripts/` 负责构建与回归。动手前请读完本文件；改变结构、数据或视觉语言前先确认不违反第 1 节的设计红线。

## 1. 设计红线（必须遵守，不要“优化”掉）

1. **乌克兰经典蓝黄配色**：旗蓝 `#0057B7`、旗黄 `#FFD700` 是全局主色（`--flag-blue` / `--flag-yellow`）。视觉母题是「Ніч над степом / 草原夜色」——第聂伯河夏夜的天蓝、星空、落日余晖、丘陵剪影、金色麦田、麦穗与刺绣纹样。**不要**退回纯深蓝极光风，也不要把配色做成暗沉无层次的蓝黑。
2. **不显示站点数量**：页面静态内容里不出现“共 N 个站点”“198”等计数徽章/角标/副标题；只有搜索过滤时的动态提示（“已筛选出 N 个站点”）和 `aria-live` 播报可以含数字。
3. **首屏不摆国旗**：hero 区域不要放国旗图片、国旗 emoji（🇺🇦）、`flag-ua` 类装饰或类似“低智”直白符号；乌克兰主题靠配色、星空、麦田、刺绣与文案表达。唯一的国旗具象是 **favicon**。
4. **favicon 固定为乌克兰国旗**：`src/favicon.svg` 上蓝 `#0057B7` 下黄 `#FFD700`，64×64 圆角；build/check 都会校验这两个色值。
5. **无顶部眉题**：不要加回 `WEBNAV · 个人导航` 之类的 eyebrow/kicker（`.hero-eyebrow`）；页面直接从主标题开始。
6. **搜索框占位文案固定**：`Stand with Ukraine. Stand for freedom.`（一字不改，`src/template.html`）。输入框实际字号 ≥16px（防 iOS 聚焦自动缩放），移动端只调整 placeholder 字号。
7. **保留页脚**：右对齐的“荣耀属于乌克兰”文本（`.footer-em`）与刺绣纹样带（`.vyshyvanka` / `#icon-vyshyvanka`）不能删。
8. **中文界面**：`<html lang="zh-CN">`；站点标题、分类名、提示、空态均为中文（站点品牌名除外）。
9. **数据基线**：6 个分类、198 个站点（与 bbylw/p 的 index.html 清单对齐）是当前内容基线。除非用户明确要求增删，不要改动站点清单、顺序、链接或图标；分类 id / 标题 / 描述改动需同步 `README.md` 与本文件中的数字。
10. **单文件、零外链**：`index.html` 必须自包含（CSS/JS/SVG/字体全部内联）。不得引入外部字体、CDN 脚本、外链图片或统计/追踪代码；CSP meta 保持 `default-src 'none'`。
11. **安全与脚本约定**：不使用 `innerHTML`（用 `createElement`/`textContent`/`replaceChildren` 等 DOM API）；不引入框架、不引入第三方 Python 包构建（`scripts/build.py`、`scripts/check.py` 只用标准库；`verify.py` 额外需要 playwright）。
12. **渐进增强与动效降级**：无 JS 时页面必须仍可读、可点、可滚动浏览（搜索过滤除外）；`prefers-reduced-motion` / `prefers-contrast` / `forced-colors` 逐项处理，**禁止**用全局 `animation-duration: 0.01ms` 一刀切。

## 2. 架构：数据流与唯一事实来源

```
src/sites.json ─┐
src/template.html ─┤
src/style.css ──────┤   scripts/build.py   →   index.html（唯一部署产物，勿手改）
src/app.js ─────────┤   （纯标准库，确定性）
src/sprite.svg ─────┤
src/favicon.svg ────┤
src/fonts/*.woff2 ──┘
```

| 文件 | 作用 | 备注 |
| --- | --- | --- |
| `src/sites.json` | 站点信息 + 6 分类与 198 站点 | 唯一数据源；`icon` 不带 `#`，形如 `icon-brands-google` |
| `src/template.html` | 页面骨架 | 6 个占位符各恰好一次：`{{CSS}}` `{{FAVICON}}` `{{NAV_ITEMS}}` `{{SECTIONS}}` `{{SPRITE}}` `{{JS}}` |
| `src/style.css` | 全部样式 | Tier1 字面色板 + Tier2 语义 token；组件样式；降级/媒体查询 |
| `src/app.js` | 全部交互 | 原生 ES module，内联到 `<script type="module">` |
| `src/sprite.svg` | SVG 图标 sprite | 以输出所需缩进**原样内嵌**（`{{SPRITE}}` 在模板中顶格）；含 Font Awesome Free 7.3.1（CC BY 4.0）与手绘符号 |
| `src/favicon.svg` | 国旗 favicon | build 时 URL-encode 成 `data:image/svg+xml,…` |
| `src/fonts/` | 子集化 woff2 + `OFL.txt` | build 时 base64 内嵌为两条 `@font-face`（normal / italic，600） |

**构建规则**：同一输入必须得到字节一致的 `index.html`。`build.py` 会校验 6 分类 / 198 站点、分类 id、`href` 必须以 `http(s)://` 开头、`icon` 必须在 sprite 中存在、favicon 含国旗双色、占位符恰好一次且无残留。修改后 `index.html` 的 sha256 会变化，这是正常的；不要试图凑旧哈希。

**注意 `sites.json` 的 `site.description`**：`build.py` 用它覆盖 `template.html` 中 `<meta name="description">` 的内容（保持文案单一来源）。要改页面描述就改 JSON。

## 3. 常用任务怎么做

### 增 / 删 / 改站点
1. 编辑 `src/sites.json` 的 `categories[].sites[]`：`{ "title": "显示名", "href": "https://…", "icon": "icon-xxx" }`，顺序即页面与搜索顺序。
2. 若用了新图标：在 `src/sprite.svg` 末尾（`</svg>` 前）添加 `<symbol id="icon-xxx" viewBox="…">…</symbol>`。Font Awesome Free 7.3.1 图标可直接内联（保留顶部 CC BY 4.0 注释）；手绘图标建议 24×24、`fill="currentColor"` / `stroke="currentColor"`。
3. 运行 `python3 scripts/build.py`。
4. 如用户明确要求改变站点总数，需同步修改 `scripts/build.py` 的 `EXPECTED_CATEGORIES` / `EXPECTED_SITES` 以及 `scripts/check.py`、`scripts/verify.py`、`README.md`、本文件中硬编码的数字与断言（`check.py` 的 `198` 多处、`verify.py` 的 198/199 等）。

### 改分类标题 / 描述 / 顺序 / id
- 全部在 `src/sites.json`：`id`（URL 安全 slug，锚点 `#id`）、`title`、`desc`。导航、分类标题 `id="{id}-title"`、描述 `id="{id}-desc"` 由 build 自动生成。
- 改 `id` 会改变锚点 URL（如 `#tools`），确认是否需要保留旧链接。
- 分类数量当前被 build 固定为 6；新增分类需同步脚本中的 `EXPECTED_CATEGORIES`、验证脚本与文档数字。

### 改样式（`src/style.css`）
- 颜色一律走 token：Tier1 字面色板（`--flag-blue` `#0057b7`、`--flag-yellow` `#ffd700`、`--blue-950…600`、`--gold-200…500`、`--ivory-50`、`--paper`、`--sky-50…200`）→ Tier2 语义 token（`--bg` `--text` `--gold` `--gold-hover-title` `--focus` 等）。组件里不要硬编码新色值；确需新增请加到 Tier1 并派生语义 token。
- 卡片配色是本项目重点：深蓝玻璃卡面 + 金/蓝徽章、悬停聚光（`--mx/--my`）、标题转金（`--gold-hover-title` `#ffe98f`），改动时保持蓝黄辨识度与文字对比度（正文 ≥ 4.5:1，大字号 ≥ 3:1）。
- 新增现代 CSS 能力（锚点定位、scroll-state、滚动驱动动画等）必须带 `@supports` / 合理回退，并在 `scripts/check.py` 的 CSS 能力清单里补断言（若该能力成为长期约束）。
- 不要在组件外覆盖根字号；字号缩放使用 `clamp()` / `rem`，保留 `<meta name="text-scale" content="scale">`。
- 触控目标在 `pointer: coarse` 下 ≥ 44px（`--target-size`），安全区使用 `env(safe-area-inset-*)`。

### 改交互（`src/app.js`）
- 单文件 IIFE，严格模式下运行；DOM 查询集中在顶部，用 DOM API 构建节点。
- 关键行为：`/` 或 `Ctrl/⌘+K` 聚焦搜索；`Enter` 打开当前首个可见结果；`Esc` 清空并恢复焦点（IME `isComposing` 期间忽略 Esc）；输入去抖 650ms 后写入 `#search-status`（`role="status" aria-live="polite"`）；过滤时同时隐藏无结果分类并更新 `hidden`；rAF 节流 scrollspy 维护 `.is-active` + `aria-current="location"` 与移动端导航自动居中；随机按钮先打开站点再播放掷骰动画（`animationend` 移除 `.is-rolling`）；`prefers-reduced-motion` 下跳过掷骰与平滑滚动。
- 修改交互后务必跑 `verify.py`，它覆盖了上述全部路径（含移动端、无 JS、reduced-motion）。

### 改页面骨架（`src/template.html`）
- 尽量只改字面量区域：`<head>` meta、hero 星空/丘陵/麦穗层、搜索区、空态、页脚、dock 按钮、sprite 注释。
- 六个占位符必须保留且各出现一次；不要手写卡片或导航 `<li>`（由 `sites.json` 生成）。
- 结构大改（新增字段/区块）要同步 `scripts/build.py` 的渲染模板与 `scripts/check.py` 的断言。

### 字体
- 现有字体是 Cormorant Garamond 600 / 600 italic 的**子集化** woff2（约 11 KB/款，仅拉丁与少量符号），只用于拉丁装饰标题与数字；正文回退到系统无衬线（Inter → PingFang SC / HarmonyOS Sans 等）。
- 更换或扩充字符：用 `fonttools` 的 `pyftsubset`（需 `brotli`）子集化后替换 `src/fonts/*.woff2`，并确认旧字符仍覆盖页面实际用到的字形。注意许可（OFL 需随附许可证文本）。不要引入外部字体 URL，也不要移除 `font-display: swap`。

## 4. 构建与验证（每次提交前必须全绿）

```bash
python3 scripts/build.py     # 生成 index.html，打印字节数/行数/sha256
python3 scripts/check.py     # 静态回归，结尾必须是 RESULT: PASS
python3 scripts/verify.py    # Chromium 运行时验证，结尾必须是 RESULT: PASS
```

- `check.py` 首先重算构建并与仓库内 `index.html` 比对——如果失败且提示不同步，先运行 `build.py`。
- `check.py` 检查内容：模板占位符、数据与渲染顺序、分类 aria 关联、id 唯一、`<use>` 解析、全部设计红线、CSP/自包含、heading 大纲、a11y 结构、CSS 能力与回退清单、reduced-motion 规则、HTML 标签平衡、woff2 魔数。
- `verify.py` 依赖 `playwright` 与本机 Chromium（默认 `/usr/local/bin/chromium`，可用 `CHROME_PATH` 覆盖）。覆盖：桌面 1440 初始状态/现代特性支持/字体内嵌加载、scroll-state 吸顶与回顶按钮、锚点跳转落点、scrollspy + `aria-current` + 锚点下划线、198 张卡片滚动显现、键盘搜索全流程（`/`、过滤、去抖播报、IME、Enter 新标签、Esc 恢复、空态、清除按钮、Ctrl+K）、过滤时高亮一致性、悬停聚光/徽章/标题变金、随机按钮弹窗与掷骰清理、回到顶部、6 个宽度（1280/1024/768/390/360/320）列数与无横向溢出、移动端导航自动居中、reduced-motion 全套、无 JS 场景、控制台零报错/警告。
- `verify.py` 中“随机按钮 / Enter 打开外链新标签页”受网络影响偶发抖动：先重跑确认；若是真实回归再修代码，不要靠删断言过关。
- 不要提交临时截图、调试输出或未使用的旧文件；`verify.py` 不应残留 DEBUG 打印。

## 5. 已否决方案与踩坑记录（不要重做）

| 事项 | 结论 | 原因 |
| --- | --- | --- |
| `content-visibility: auto` | **不用** | 各宽度下深链锚点落点漂移（虽指南提及，实测不可接受） |
| 原生 `scroll-target-group` / `:target-current` | **不用** | Chromium 146 中当搜索无结果使所有 section 隐藏时渲染进程崩溃；仍用 rAF scrollspy + `aria-current` |
| `scroll-padding-bottom` | **不加** | 会让 `view()` 动画 entry 起点偏移（只保留 `scroll-padding-top: var(--nav-h)`） |
| `.icon-sprite` 给尺寸 | **禁止** | 旧版曾出现 300×150 占位框；必须零占位（`inline-size: 0; block-size: 0; overflow: hidden; position: absolute` 等） |
| 全局 `animation-duration: 0.01ms` | **禁止** | 一刀切破坏滚动驱动动画与交互动画；只做针对性 `prefers-reduced-motion` 覆盖 |
| `innerHTML` | **禁止** | 安全与 CSP 约定；全部 DOM API 重建 |
| 卡片标题用 `span`/`div` | **禁止** | 必须是 `<h3 class="card-title">`（1×h1 / 6×h2 / 199×h3，含空态一个 h3） |
| `src/sprite.svg` 重新缩进 | 谨慎 | 该文件**原样内嵌**，重排缩进会引发整段产物 diff；功能不受影响，但改完必须重跑全部校验 |
| 手改 `index.html` | **禁止** | `check.py` 会重算构建并比对，手改必被抓出；所有改动落 `src/` 再构建 |
| 顶部眉题 / 站点数量 / 国旗装饰 | **禁止** | 见第 1 节红线（用户明确否决过） |

`src/sprite.svg` 顶部有历史注释说明 Font Awesome 图标来源（CC BY 4.0），不要删除该注释。

## 6. 设计系统速查

- **色板**：旗蓝 `#0057b7`、旗黄 `#ffd700`；夜空底 `--blue-950 #021029` / `--blue-900 #041736` / `--blue-850 #062150`；麦金 `--gold-400 #ffd447` / `--gold-300 #ffe57a` / `--gold-200 #fff0b3`；正文 `--sky-50 #eef2fb`，次级 `--sky-200 #a9c2ea`；象牙 `--ivory-50 #fff6dc`；焦点环 `#ffe066`。
- **字体**：无衬线 `--font-sans`（Inter → 系统中文字体）；衬线 `--font-serif`（Cormorant Garamond 子集 + 中文宋体回退），用于拉丁装饰标题等；等宽 `--font-mono` 用于快捷键提示。正文根字号 16px 不锁定。
- **布局**：`--nav-h: 4.2rem`；网格 `auto-fill` + `minmax()` 自适应列数（1440→8 列 … 320→2 列，具体见 `verify.py` 矩阵）；内容最大宽度与留白在 `.shell` / `.category` 等容器内。
- **组件/类名索引**：`.skip-link`、`.icon-sprite`、`.scroll-progress`、`.site-nav`（`@container scroll-state(stuck: top)`）、`.nav-track`、`.nav-list`（`::before` 锚点定位下划线）、`.hero`（`.hero-land`、`.wheat-left/right`、`.firefly`、`.star`）、`<search class="search-form">`（`#site-search`、`#search-hint`、`#search-clear`、`#search-kbd`、`#search-status`）、`.category`（`.category-head`、`.category-title-row`、`.category-mark`、`.category-line`、`.category-desc`）、`.link-grid` / `.link-card`（`.card-medallion`、`.card-icon`、`.card-title`）、`.empty-state`、`.dock`（`#random-btn`、`#top-btn`）、`.footer-em`、`.vyshyvanka`。
- **卡片交互**：悬停时 `--mx/--my` 百分比聚光、卡片上移 4px、徽章渐变高亮、标题转 `#ffe98f`；`prefers-reduced-motion` 下取消位移。
- **主题**：仅暗色主题（`color-scheme: dark`），没有主题切换按钮（`theme-toggle` 已删除，不要加回）。

## 7. 提交与发布

- 提交信息简洁明确（中文或英文均可，参考历史：`Update search placeholder slogan`、`Remove hero kicker label`）。
- **每次提交默认带上 AI 协作者 trailer**：

  ```
  Co-authored-by: antigravity-for-github[bot] <334007313+antigravity-for-github[bot]@users.noreply.github.com>
  ```

- 提交前顺序：改 `src/` → `python3 scripts/build.py` → `python3 scripts/check.py` → `python3 scripts/verify.py` → `git add -A`（不要带临时文件）→ `git commit` → `git push origin main`。
- 用户已授权长期 GitHub 凭证（`credential.helper=store`，配置在全局 `~/.config/gh/hosts.yml` / `~/.git-credentials`），**不要**重新发起 OAuth/Device Flow，也不要改动凭证配置。
- 提交内容应同时包含 `src/`、`scripts/`、重建后的 `index.html` 与必要的文档同步。
- 若环境提供 `lark-cli` 且需要更新在线预览：`cd <仓库根目录> && lark-cli apps +deploy --file-path ./index.html --app-id app_17mdwypkd3b`（`cd` 与 `--file-path ./index.html` 必须同一条命令），再用 `lark-cli apps +release-get --app-id app_17mdwypkd3b --release-id <id>` 轮询到 `status=finished`。发布成功后对外只交付在线地址，不在正文中直接贴 `doubao.link` 链接，也不再访问该链接自检。
- 若环境没有 `lark-cli`，忽略上一条：`index.html` 本身即可直接部署到任意静态托管。

## 8. 性能与体积预算

- 当前 `index.html` 约 249 KB：CSS ≈ 70 KB、SVG sprite ≈ 77 KB、内联字体 ≈ 23 KB、其余 HTML/JS。
- 不新增位图或大体积 base64 资源；新增图标优先用 `<symbol>`（压缩路径），新增字体必须先子集化。
- 脚本保持零依赖、首屏同步执行的小体积；`<script type="module">` 内联即可，不要拆分请求。
- 不要为了“现代”而堆砌未使用的 CSS 能力；每项新特性都要有回退并进 `check.py` 清单。