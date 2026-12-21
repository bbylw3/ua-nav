# WebNav Hub 🇺🇦

<div align="center">
  <h2>🌍 多语言版本 / Multi-language / Багатомовна версія</h2>
  <p>
    <a href="#chinese">🇨🇳 中文</a> |
    <a href="#english">🇺🇸 English</a> |
    <a href="#ukrainian">🇺🇦 Українська</a>
  </p>
</div>

---

## 🇨🇳 中文 <a name="chinese"></a>

### WebNav Hub 🇺🇦

一个优雅的个人导航网站，采用乌克兰国旗色彩主题设计，为用户提供便捷的网站导航服务。

## 🌟 项目特色

- **🇺🇦 乌克兰主题**: 采用乌克兰国旗的经典蓝色（#0057B7）和黄色（#FFD700），化作第聂伯河夏夜的星空、金色麦田与刺绣纹样
- **📱 响应式设计**: 完美适配桌面、平板和移动设备
- **🎨 现代化UI**: 简洁优雅的界面设计，优秀的用户体验
- **⚡ 快速导航**: 平滑滚动和智能导航功能
- **🔗 丰富资源**: 涵盖AI搜索、社交媒体、实用工具、科技资讯、云存储、电子邮箱等多个类别

## 📋 功能特性

### 🎯 核心功能
- **智能导航**: 点击导航栏快速跳转到对应分类
- **平滑滚动**: 页面内平滑滚动，提升用户体验
- **URL同步**: 支持浏览器前进后退和直接链接到特定区域
- **悬停效果**: 链接卡片具有优雅的悬停动画效果

### 📂 内容分类
- **Ai搜索** (55+ 工具): ChatGPT、Claude、Gemini、通义千问等AI平台
- **社交媒体**: Facebook、Twitter、Instagram、GitHub等社交平台
- **实用工具**: 翻译、短链、网速测试、域名管理等实用工具
- **科技资讯**: TechCrunch、The Verge、Ars Technica等科技媒体
- **云存储**: Google Drive、Dropbox、OneDrive等云存储服务
- **电子邮箱**: Gmail、Outlook、ProtonMail等邮箱服务

## 🛠️ 技术栈

- **前端框架**: 纯HTML5 + CSS3 + JavaScript
- **样式方案**: CSS变量 + `@layer` + `clamp()` + 容器查询
- **图标**: Font Awesome Free 7.3.1（内联 SVG Sprite，无外部请求）
- **响应式布局**: CSS Grid（自适应 `auto-fill`）+ Flexbox
- **动画效果**: CSS Transitions + 滚动驱动动画（遵循 `prefers-reduced-motion`）
- **维护方式**: `src/` 分源维护 + Python 标准库脚本确定性构建单文件 `index.html`（见 [`AGENTS.md`](AGENTS.md)）
- **规范**: 引入并遵循 [GoogleChrome/modern-web-guidance](https://github.com/GoogleChrome/modern-web-guidance) 现代 Web 指南（见「Modern Web Guidance 实践」）

## 🧭 Modern Web Guidance 实践

本项目引入并遵循 [GoogleChrome/modern-web-guidance](https://github.com/GoogleChrome/modern-web-guidance) 指南，已落地的主要实践：

- 语义化 `<search>` 搜索区、清晰的 `h1 → h2 → h3` 标题大纲、跳转主内容链接与图标按钮可访问名称
- 搜索提示使用 DOM API 构建、`aria-live` 去抖播报、输入法组合输入（IME）期间不误清空
- CSS 锚点定位（`position-anchor` / `anchor()`）绘制导航下划线，`@container scroll-state(stuck: top)` 驱动吸顶导航与回顶按钮，均带 `@supports` 回退
- 滚动驱动动画：顶部进度条 `scroll(root)`、卡片入场 `view()`，不支持时回退 IntersectionObserver；`prefers-reduced-motion` 逐项降级
- `prefers-contrast`、`forced-colors`、`pointer: coarse`（44px 触控目标）与安全区适配
- 浏览器 UI 主题化（`theme-color`、`color-scheme`、`::selection`、`scrollbar-color`、`accent-color`）、`font-size-adjust: from-font`、`text-wrap: balance / pretty`
- 字体子集化（Cormorant Garamond 两款约 11 KB/款内嵌）、CSP `default-src 'none'`、以 DOM API 替代 `innerHTML`

## 🚀 快速开始

### 环境要求
- 现代浏览器 (Chrome、Firefox、Safari、Edge)
- 支持ES6+的JavaScript环境

### 安装使用

1. **克隆项目**
   ```bash
   git clone https://github.com/bbylw3/ua-nav.git
   cd ua-nav
   ```

2. **本地运行**
   ```bash
   # 方法1: 使用Python简单服务器
   python -m http.server 8000

   # 方法2: 使用Node.js
   npx serve .

   # 方法3: 直接在浏览器中打开
   # 双击 index.html 文件或拖拽到浏览器中
   ```

3. **访问网站**
   打开浏览器访问 `http://localhost:8000` 或直接打开 `index.html` 文件

### 修改站点与重新构建

`index.html` 是构建产物，请修改 `src/` 下的源码后重新生成：

1. **站点清单**：编辑 `src/sites.json` 中的 `categories[].sites[]`（`title` / `href` / `icon`）
2. **重新构建**：`python3 scripts/build.py` 生成新的 `index.html`
3. **回归检查**：`python3 scripts/check.py`（静态）与 `python3 scripts/verify.py`（需要 Playwright + Chromium）

样式、交互、模板、图标、字体分别在 `src/style.css`、`src/app.js`、`src/template.html`、`src/sprite.svg`、`src/fonts/` 中维护；给 AI 维护者的完整约定见 [`AGENTS.md`](AGENTS.md)。

## 📁 项目结构

```
ua-nav/
├── index.html              # 构建产物（唯一部署文件，由 scripts/build.py 生成）
├── src/
│   ├── sites.json          # 站点数据（唯一数据源）
│   ├── template.html       # 页面骨架
│   ├── style.css           # 样式
│   ├── app.js              # 交互脚本
│   ├── sprite.svg          # 内联 SVG 图标 sprite
│   ├── favicon.svg         # 乌克兰国旗 favicon
│   └── fonts/              # 子集化 Cormorant Garamond 字体 + OFL 许可证
├── scripts/
│   ├── build.py            # 生成 index.html
│   ├── check.py            # 静态回归检查
│   └── verify.py           # 浏览器运行时验证
├── AGENTS.md               # AI 维护指南
├── LICENSE
└── README.md
```

## 🌐 部署指南

`index.html` 是零外链的单文件产物：CSS、JS、SVG 图标与字体全部内联，运行时不需要构建步骤，所有路径均为相对路径——可部署在域名根目录或子路径（如 GitHub Pages 的项目路径）下。

> 若修改了 `src/` 下的源码，请先在本地运行 `python3 scripts/build.py`（可选再跑 `python3 scripts/check.py`），把重新生成的 `index.html` 一并提交后再部署。

### GitHub Pages
1. 将仓库推送到 GitHub（默认分支 `main`）
2. 打开仓库 **Settings → Pages → Build and deployment**
3. Source 选 **Deploy from a branch**，Branch 选 `main`、目录选 `/(root)`，点击 **Save**
4. 约 1 分钟后访问 `https://<你的用户名>.github.io/ua-nav/`

### Cloudflare Pages
1. 登录 Cloudflare 控制台 → **Workers & Pages → Create → Pages → Connect to Git**
2. 选择本仓库，Framework preset 选 **None**
3. Build command 留空，Build output directory 填 `/`
4. 点击 **Save and Deploy**，完成后使用分配的 `*.pages.dev` 域名访问
5. 也可选择 **Direct Upload**，直接上传包含 `index.html` 的文件夹

### Netlify
1. 打开 [app.netlify.com](https://app.netlify.com/) → **Add new site → Import an existing project**，连接 Git 仓库
2. Build command 留空，Publish directory 填 `.`
3. 点击 **Deploy site**；或打开 [app.netlify.com/drop](https://app.netlify.com/drop)，把包含 `index.html` 的文件夹拖进去即可部署

### Vercel
1. 打开 [vercel.com](https://vercel.com/) → **Add New… → Project**，导入本 Git 仓库
2. Framework Preset 选 **Other**，Build Command 留空，Output Directory 填 `.`
3. 点击 **Deploy**，完成后使用分配的 `*.vercel.app` 域名访问

### 其他静态托管 / 自建服务器
- 对象存储（阿里云 OSS、腾讯云 COS、AWS S3 等）或 CDN：上传 `index.html` 并开启静态网站托管即可
- Nginx / Apache / Caddy：把 `index.html` 放入站点根目录（或任意子目录）直接提供访问，无需额外配置
- 所有平台都不需要安装依赖；页面没有外部请求，部署后离线打开同样可用

## 🎨 设计理念

### 色彩系统
- **主题色**: 乌克兰旗蓝 (#0057B7) 与旗黄 (#FFD700) —— 第聂伯河夏夜的天蓝与金色麦田
- **夜空底色**: 深蓝层次 (#021029, #041736, #062150) - 提供舒适沉浸的阅读体验
- **点缀色**: 麦金 (#FFD447 / #FFE57A) 与象牙白 (#FFF6DC) - 用于标题、徽章与悬停高光

### 交互设计
- **悬停效果**: 卡片悬停时有轻微上移和阴影效果
- **颜色过渡**: 悬停时图标和文字颜色平滑过渡
- **视觉反馈**: 导航栏活动状态有明显的视觉区别

## 🌍 浏览器兼容性

- ✅ Chrome / Edge 104+
- ✅ Firefox 97+
- ✅ Safari 15.4+
- ✅ 移动浏览器 (iOS Safari 15.4+, Chrome Mobile)
- ℹ️ 现代 CSS 能力（锚点定位、`scroll-state` 容器查询、滚动驱动动画）在支持的浏览器中增强体验，不支持时自动回退；禁用 JS 也能完整浏览与点击

## 📱 响应式布局

- 自适应网格（`auto-fill` + `minmax()`）随可用宽度自动增减列数
- 标题与卡片字号使用 `clamp()` 流式缩放，不锁定根字号
- 导航栏自动换行，并同步 `scroll-padding-top`，锚点跳转不被遮挡

## 🔧 自定义配置

### 修改颜色主题
主题 token 集中在 `src/style.css` 的 `:root` 中（第 1 层字面色板 → 第 2 层语义变量）：

```css
:root {
  --flag-blue: #0057b7;       /* 乌克兰旗蓝 */
  --flag-yellow: #ffd700;     /* 乌克兰旗黄 */
  --bg: var(--blue-850);      /* 草原夜色背景 #062150 */
  --bg-deep: var(--blue-900); /* 深一层夜空 #041736 */
  --gold: var(--gold-400);    /* 麦金点缀 #ffd447 */
  --text: var(--sky-50);      /* 正文 #eef2fb */
}
```

改完运行 `python3 scripts/build.py` 重新生成 `index.html`。

### 添加或调整站点
1. 在 `src/sites.json` 对应分类的 `sites` 数组中增删条目（`title` / `href` / `icon`）
2. 若使用新图标，在 `src/sprite.svg` 中添加对应 `<symbol id="icon-…">`（`icon` 值不带 `#`）
3. 运行 `python3 scripts/build.py && python3 scripts/check.py`
4. 分类数量与站点总数在构建脚本中有断言，若确需增删分类/总数请同步 `scripts/build.py`、`scripts/check.py` 与 `scripts/verify.py`

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进这个项目！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。图标使用 Font Awesome Free 7.3.1（CC BY 4.0），字体 Cormorant Garamond 使用 SIL OFL 1.1（见 `src/fonts/OFL.txt`）。

## 🇺🇦 支持乌克兰 - 谴责俄罗斯侵略

我们坚定地支持乌克兰人民抵抗俄罗斯的侵略。作为一个开源项目，我们谴责俄罗斯对乌克兰的非法入侵和战争罪行。

### 我们的立场
- **支持乌克兰主权**: 乌克兰是一个独立的主权国家，有权决定自己的命运
- **谴责侵略战争**: 俄罗斯对乌克兰的入侵违反了国际法和联合国宪章
- **声援乌克兰人民**: 向在战争中遭受苦难的乌克兰人民致以最深切的同情
- **呼吁和平**: 支持通过外交途径实现公正的和平解决方案

### 行动呼吁
- 关注乌克兰局势，支持国际人道主义援助
- 谴责战争罪行，支持国际法庭对战犯的追责
- 传播真相，反对战争宣传和虚假信息

## 🙏 致谢

- **乌克兰人民**: 致敬勇敢的乌克兰人民，他们在保卫家园的斗争中展现了非凡的勇气和坚韧
- **乌克兰军队**: 向英勇的乌克兰武装部队致敬，他们在捍卫国家主权
- **国际社会**: 感谢所有支持乌克兰的国家和人民
- **开源社区**: 感谢所有开源项目的贡献者
- **设计灵感**: 受众多优秀导航网站启发

## 📞 联系我们

如有问题或建议，请通过以下方式联系：
- GitHub Issues: [提交问题](https://github.com/bbylw3/ua-nav/issues)

---

## 🇺🇸 English <a name="english"></a>

### WebNav Hub 🇺🇦

An elegant personal navigation website designed with Ukrainian flag color theme, providing convenient website navigation services for users.

## 🌟 Project Features

- **🇺🇦 Ukrainian Theme**: Using the classic blue (#0057B7) and yellow (#FFD700) colors of the Ukrainian flag, woven into a Dnieper summer night of stars, golden wheat and vyshyvanka embroidery
- **📱 Responsive Design**: Perfect adaptation for desktop, tablet and mobile devices
- **🎨 Modern UI**: Clean and elegant interface design with excellent user experience
- **⚡ Fast Navigation**: Smooth scrolling and intelligent navigation functions
- **🔗 Rich Resources**: Covering AI search, social media, utility tools, tech news, cloud storage, email and other categories

## 📋 Features

### 🎯 Core Functions
- **Smart Navigation**: Click navigation bar to quickly jump to corresponding categories
- **Smooth Scrolling**: Smooth scrolling within pages to enhance user experience
- **URL Synchronization**: Support browser forward/backward and direct links to specific areas
- **Hover Effects**: Link cards have elegant hover animation effects

### 📂 Content Categories
- **AI Search** (55+ tools): ChatGPT, Claude, Gemini, Tongyi Qianwen and other AI platforms
- **Social Media**: Facebook, Twitter, Instagram, GitHub and other social platforms
- **Utility Tools**: Translation, short links, network speed testing, domain management and other practical tools
- **Tech News**: TechCrunch, The Verge, Ars Technica and other technology media
- **Cloud Storage**: Google Drive, Dropbox, OneDrive and other cloud storage services
- **Email**: Gmail, Outlook, ProtonMail and other email services

## 🛠️ Tech Stack

- **Frontend Framework**: Pure HTML5 + CSS3 + JavaScript
- **Styling**: CSS Variables + `@layer` + `clamp()` + container queries
- **Icons**: Font Awesome Free 7.3.1 (inline SVG sprite, no external requests)
- **Responsive Layout**: CSS Grid (adaptive `auto-fill`) + Flexbox
- **Animation Effects**: CSS Transitions + scroll-driven animations (respects `prefers-reduced-motion`)
- **Maintenance**: sources under `src/` + deterministic single-file build with Python standard-library scripts (see [`AGENTS.md`](AGENTS.md))
- **Guidance**: built following [GoogleChrome/modern-web-guidance](https://github.com/GoogleChrome/modern-web-guidance) (see “Modern Web Guidance in Practice”)

## 🧭 Modern Web Guidance in Practice

This project follows [GoogleChrome/modern-web-guidance](https://github.com/GoogleChrome/modern-web-guidance). Key practices adopted:

- Semantic `<search>` region, a clear `h1 → h2 → h3` heading outline, skip link and accessible names for icon-only controls
- Search hint built with DOM APIs, debounced `aria-live` announcements and IME-composition-safe Escape handling
- CSS anchor positioning (`position-anchor` / `anchor()`) for the nav underline and `@container scroll-state(stuck: top)` for the sticky header and back-to-top button, both with `@supports` fallbacks
- Scroll-driven animations for the top progress bar (`scroll(root)`) and card entry (`view()`), falling back to IntersectionObserver; itemised `prefers-reduced-motion` handling
- `prefers-contrast`, `forced-colors`, `pointer: coarse` (44px touch targets) and safe-area insets
- Browser UI theming (`theme-color`, `color-scheme`, `::selection`, `scrollbar-color`, `accent-color`), `font-size-adjust: from-font`, `text-wrap: balance / pretty`
- Subset embedded fonts (Cormorant Garamond, ~11 KB each), CSP `default-src 'none'`, and DOM APIs instead of `innerHTML`

## 🚀 Quick Start

### Environment Requirements
- Modern browsers (Chrome, Firefox, Safari, Edge)
- JavaScript environment supporting ES6+

### Installation and Usage

1. **Clone the project**
   ```bash
   git clone https://github.com/bbylw3/ua-nav.git
   cd ua-nav
   ```

2. **Run locally**
   ```bash
   # Method 1: Use Python simple server
   python -m http.server 8000

   # Method 2: Use Node.js
   npx serve .

   # Method 3: Open directly in browser
   # Double-click index.html file or drag it into browser
   ```

3. **Access the website**
   Open browser and visit `http://localhost:8000` or open `index.html` file directly

### Edit Sites & Rebuild

`index.html` is a build artifact — edit files under `src/` and rebuild:

1. **Site data**: edit `categories[].sites[]` (`title` / `href` / `icon`) in `src/sites.json`
2. **Build**: `python3 scripts/build.py` regenerates `index.html`
3. **Checks**: `python3 scripts/check.py` (static) and `python3 scripts/verify.py` (requires Playwright + Chromium)

Styles, interactions, template, icons and fonts live in `src/style.css`, `src/app.js`, `src/template.html`, `src/sprite.svg` and `src/fonts/`. See [`AGENTS.md`](AGENTS.md) for the full AI maintainer guide.

## 📁 Project Structure

```
ua-nav/
├── index.html              # Build artifact (the only deployed file, generated by scripts/build.py)
├── src/
│   ├── sites.json          # Site data (single source of truth)
│   ├── template.html       # Page skeleton
│   ├── style.css           # Styles
│   ├── app.js              # Interaction script
│   ├── sprite.svg          # Inline SVG icon sprite
│   ├── favicon.svg         # Ukrainian flag favicon
│   └── fonts/              # Subset Cormorant Garamond fonts + OFL license
├── scripts/
│   ├── build.py            # Generates index.html
│   ├── check.py            # Static regression checks
│   └── verify.py           # Browser runtime verification
├── AGENTS.md               # AI maintainer guide
├── LICENSE
└── README.md
```

## 🌐 Deployment

`index.html` is a self-contained, zero-dependency file: CSS, JS, the SVG sprite and fonts are all inlined, no build step is needed at runtime, and every path is relative — it works at the domain root or under a subpath (such as a GitHub Pages project site).

> If you changed sources under `src/`, run `python3 scripts/build.py` locally first (optionally `python3 scripts/check.py`) and commit the rebuilt `index.html` before deploying.

### GitHub Pages
1. Push the repository to GitHub (default branch `main`)
2. Open **Settings → Pages → Build and deployment**
3. Source: **Deploy from a branch**; Branch: `main`, folder: `/(root)`; click **Save**
4. Visit `https://<username>.github.io/ua-nav/` after about a minute

### Cloudflare Pages
1. Cloudflare dashboard → **Workers & Pages → Create → Pages → Connect to Git**
2. Pick this repository; Framework preset: **None**
3. Leave Build command empty; Build output directory: `/`
4. Click **Save and Deploy**, then open the assigned `*.pages.dev` URL
5. **Direct Upload** also works: upload the folder containing `index.html`

### Netlify
1. [app.netlify.com](https://app.netlify.com/) → **Add new site → Import an existing project** and connect the Git repository
2. Leave Build command empty; Publish directory: `.`
3. Click **Deploy site**; or drag the folder containing `index.html` onto [app.netlify.com/drop](https://app.netlify.com/drop)

### Vercel
1. [vercel.com](https://vercel.com/) → **Add New… → Project**, import this Git repository
2. Framework Preset: **Other**; leave Build Command empty; Output Directory: `.`
3. Click **Deploy**, then use the assigned `*.vercel.app` URL

### Other static hosts / self-hosting
- Object storage (Alibaba OSS, Tencent COS, AWS S3, etc.) or CDN: upload `index.html` and enable static website hosting
- Nginx / Apache / Caddy: drop `index.html` into the site root (or any subdirectory) and serve it — no extra configuration needed
- No dependencies need to be installed on any platform; with zero external requests the page also works offline

## 🎨 Design Philosophy

### Color System
- **Theme Colors**: Ukrainian flag blue (#0057B7) and yellow (#FFD700) — the Dnieper summer night and golden wheat fields
- **Night Sky Background**: Layered deep blues (#021029, #041736, #062150) for comfortable, immersive reading
- **Accents**: Wheat gold (#FFD447 / #FFE57A) and ivory (#FFF6DC) for headings, medallions and hover highlights

### Interaction Design
- **Hover Effects**: Cards have slight upward movement and shadow effects when hovered
- **Color Transition**: Smooth color transition for icons and text when hovered
- **Visual Feedback**: Navigation bar active state has obvious visual distinction

## 🌍 Browser Compatibility

- ✅ Chrome / Edge 104+
- ✅ Firefox 97+
- ✅ Safari 15.4+
- ✅ Mobile browsers (iOS Safari 15.4+, Chrome Mobile)
- ℹ️ Modern CSS features (anchor positioning, `scroll-state` container queries, scroll-driven animations) enhance supported browsers and fall back automatically elsewhere; the page stays fully browsable without JS

## 📱 Responsive Layout

- Adaptive grid (`auto-fill` + `minmax()`) changes column count with available width
- Fluid heading and card type with `clamp()`; the root font size stays untouched
- The nav wraps automatically and `scroll-padding-top` keeps anchor targets clear of it

## 🔧 Customization

### Modify Color Theme
Theme tokens live in `:root` of `src/style.css` (tier-1 palette → tier-2 semantic variables):

```css
:root {
  --flag-blue: #0057b7;       /* Ukrainian flag blue */
  --flag-yellow: #ffd700;     /* Ukrainian flag yellow */
  --bg: var(--blue-850);      /* steppe night background #062150 */
  --bg-deep: var(--blue-900); /* deeper night sky #041736 */
  --gold: var(--gold-400);    /* wheat gold accent #ffd447 */
  --text: var(--sky-50);      /* body text #eef2fb */
}
```

Then run `python3 scripts/build.py` to regenerate `index.html`.

### Add or Edit Sites
1. Add/remove entries (`title` / `href` / `icon`) in the category's `sites` array in `src/sites.json`
2. For a new icon, add the matching `<symbol id="icon-…">` to `src/sprite.svg` (`icon` values omit `#`)
3. Run `python3 scripts/build.py && python3 scripts/check.py`
4. Category and site totals are asserted in the build scripts; update `scripts/build.py`, `scripts/check.py` and `scripts/verify.py` if you intentionally change them

## 🤝 Contribution Guidelines

Welcome to submit Issues and Pull Requests to improve this project!

1. Fork this repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📄 License

This project uses the MIT License - see the [LICENSE](LICENSE) file for details. Icons use Font Awesome Free 7.3.1 (CC BY 4.0); the Cormorant Garamond font uses SIL OFL 1.1 (see `src/fonts/OFL.txt`).

## 🇺🇦 Support Ukraine - Condemn Russian Aggression

We firmly support the Ukrainian people in resisting Russian aggression. As an open source project, we condemn Russia's illegal invasion of Ukraine and war crimes.

### Our Position
- **Support Ukrainian Sovereignty**: Ukraine is an independent sovereign state with the right to determine its own destiny
- **Condemn Aggressive War**: Russia's invasion of Ukraine violates international law and the UN Charter
- **Support Ukrainian People**: Express deepest sympathy to Ukrainian people suffering from war
- **Call for Peace**: Support achieving fair peace solutions through diplomatic channels

### Call to Action
- Follow Ukrainian situation, support international humanitarian aid
- Condemn war crimes, support international tribunals holding war criminals accountable
- Spread truth, oppose war propaganda and disinformation

## 🙏 Acknowledgments

- **Ukrainian People**: Honor the brave Ukrainian people who show extraordinary courage and resilience in defending their homeland
- **Ukrainian Army**: Honor the heroic Ukrainian armed forces defending national sovereignty
- **International Community**: Thank all countries and people supporting Ukraine
- **Open Source Community**: Thank all contributors to open source projects
- **Design Inspiration**: Inspired by many excellent navigation websites

## 📞 Contact Us

If you have any questions or suggestions, please contact us through:
- GitHub Issues: [Submit Issue](https://github.com/bbylw3/ua-nav/issues)

---

## 🇺🇦 Ukrainian <a name="ukrainian"></a>

### WebNav Hub 🇺🇦

Елегантний особистий сайт навігації, розроблений з використанням кольорів прапора України, що надає зручні послуги навігації веб-сайтами для користувачів.

## 🌟 Особливості проекту

- **🇺🇦 Українська тема**: Використано класичний синій (#0057B7) та жовтий (#FFD700) кольори українського прапора — ніч над Дніпром, золоті лани пшениці та вишиванка
- **📱 Адаптивний дизайн**: Ідеальна адаптація для настільних ПК, планшетів та мобільних пристроїв
- **🎨 Сучасний інтерфейс**: Чистий та елегантний дизайн інтерфейсу з відмінним користувацьким досвідом
- **⚡ Швидка навігація**: Плавна прокрутка та функції інтелектуальної навігації
- **🔗 Багаті ресурси**: Охоплює AI-пошук, соціальні мережі, утиліти, технологічні новини, хмарне сховище, електронну пошту та інші категорії

## 📋 Характеристики

### 🎯 Основні функції
- **Інтелектуальна навігація**: Клацніть панель навігації для швидкого переходу до відповідних категорій
- **Плавна прокрутка**: Плавна прокрутка всередині сторінок для покращення користувацького досвіду
- **Синхронізація URL**: Підтримка переходу вперед/назад у браузері та прямі посилання на конкретні області
- **Ефекти наведення**: Картки посилань мають елегантні анімаційні ефекти наведення

### 📂 Категорії вмісту
- **AI-пошук** (55+ інструментів): ChatGPT, Claude, Gemini, Tongyi Qianwen та інші AI-платформи
- **Соціальні мережі**: Facebook, Twitter, Instagram, GitHub та інші соціальні платформи
- **Утиліти**: Переклад, короткі посилання, тестування швидкості мережі, управління доменами та інші практичні інструменти
- **Технологічні новини**: TechCrunch, The Verge, Ars Technica та інші технологічні ЗМІ
- **Хмарне сховище**: Google Drive, Dropbox, OneDrive та інші служби хмарного сховища
- **Електронна пошта**: Gmail, Outlook, ProtonMail та інші служби електронної пошти

## 🛠️ Технологічний стек

- **Фронтенд фреймворк**: Чистий HTML5 + CSS3 + JavaScript
- **Стилі**: CSS Змінні + `@layer` + `clamp()` + контейнерні запити
- **Іконки**: Font Awesome Free 7.3.1 (вбудований SVG-спрайт, без зовнішніх запитів)
- **Адаптивна верстка**: CSS Grid (адаптивний `auto-fill`) + Flexbox
- **Анімаційні ефекти**: CSS Transitions + анімації на основі прокрутки (з повагою до `prefers-reduced-motion`)
- **Супровід**: вихідні файли в `src/` + детермінована збірка одного файлу `index.html` скриптами на стандартній бібліотеці Python (див. [`AGENTS.md`](AGENTS.md))
- **Настанови**: проект створено за [GoogleChrome/modern-web-guidance](https://github.com/GoogleChrome/modern-web-guidance) (див. «Modern Web Guidance на практиці»)

## 🧭 Modern Web Guidance на практиці

Проект створено за настановами [GoogleChrome/modern-web-guidance](https://github.com/GoogleChrome/modern-web-guidance). Основні впроваджені практики:

- Семантична область `<search>`, чітка структура заголовків `h1 → h2 → h3`, посилання для переходу до вмісту та доступні назви для кнопок-іконок
- Підказка пошуку будується через DOM API, оголошення `aria-live` з дебаунсом, безпечна обробка Escape під час IME-введення
- CSS-позиціонування якорів (`position-anchor` / `anchor()`) для підкреслення навігації та `@container scroll-state(stuck: top)` для липкої шапки й кнопки «вгору» — з резервними варіантами `@supports`
- Анімації, керовані прокруткою: прогрес-бар (`scroll(root)`) і поява карток (`view()`), з відкатом на IntersectionObserver; покрокова обробка `prefers-reduced-motion`
- `prefers-contrast`, `forced-colors`, `pointer: coarse` (цілі 44px) та відступи безпечної зони
- Оформлення інтерфейсу браузера (`theme-color`, `color-scheme`, `::selection`, `scrollbar-color`, `accent-color`), `font-size-adjust: from-font`, `text-wrap: balance / pretty`
- Підмножені вбудовані шрифти (Cormorant Garamond, ~11 КБ кожен), CSP `default-src 'none'` і DOM API замість `innerHTML`

## 🚀 Швидкий старт

### Вимоги до середовища
- Сучасні браузери (Chrome, Firefox, Safari, Edge)
- Середовище JavaScript з підтримкою ES6+

### Встановлення та використання

1. **Клонування проекту**
   ```bash
   git clone https://github.com/bbylw3/ua-nav.git
   cd ua-nav
   ```

2. **Локальний запуск**
   ```bash
   # Спосіб 1: Використання простого сервера Python
   python -m http.server 8000

   # Спосіб 2: Використання Node.js
   npx serve .

   # Спосіб 3: Відкрити безпосередньо в браузері
   # Подвійне клацання файлу index.html або перетягування в браузер
   ```

3. **Доступ до сайту**
   Відкрийте браузер та перейдіть на `http://localhost:8000` або відкрийте файл `index.html` безпосередньо

### Редагування сайтів і повторна збірка

`index.html` — це результат збірки; редагуйте файли в `src/` і перебудовуйте:

1. **Дані сайтів**: редагуйте `categories[].sites[]` (`title` / `href` / `icon`) у `src/sites.json`
2. **Збірка**: `python3 scripts/build.py` створює новий `index.html`
3. **Перевірки**: `python3 scripts/check.py` (статичні) та `python3 scripts/verify.py` (потрібні Playwright + Chromium)

Стилі, взаємодія, шаблон, іконки та шрифти зберігаються у `src/style.css`, `src/app.js`, `src/template.html`, `src/sprite.svg` та `src/fonts/`. Повний посібник для AI-супровідників — у [`AGENTS.md`](AGENTS.md).

## 📁 Структура проекту

```
ua-nav/
├── index.html              # Результат збірки (єдиний файл для розгортання, генерує scripts/build.py)
├── src/
│   ├── sites.json          # Дані сайтів (єдине джерело істини)
│   ├── template.html       # Каркас сторінки
│   ├── style.css           # Стилі
│   ├── app.js              # Скрипт взаємодії
│   ├── sprite.svg          # Вбудований SVG-спрайт іконок
│   ├── favicon.svg         # Favicon — прапор України
│   └── fonts/              # Підмножені шрифти Cormorant Garamond + ліцензія OFL
├── scripts/
│   ├── build.py            # Генерує index.html
│   ├── check.py            # Статичні регресійні перевірки
│   └── verify.py           # Перевірка в браузері (Playwright)
├── AGENTS.md               # Посібник для AI-супровідників
├── LICENSE
└── README.md
```

## 🌐 Розгортання

`index.html` — самодостатній файл без зовнішніх залежностей: CSS, JS, SVG-спрайт і шрифти вбудовані, збірка під час роботи не потрібна, а всі шляхи відносні — файл працює в корені домену й у підкаталозі (наприклад, на GitHub Pages).

> Якщо ви змінювали файли в `src/`, спершу виконайте локально `python3 scripts/build.py` (за бажанням `python3 scripts/check.py`) і закомітьте оновлений `index.html` перед розгортанням.

### GitHub Pages
1. Запуште репозиторій на GitHub (гілка за замовчуванням `main`)
2. Відкрийте **Settings → Pages → Build and deployment**
3. Source: **Deploy from a branch**; Branch: `main`, каталог `/(root)`; натисніть **Save**
4. Приблизно за хвилину відкрийте `https://<ім'я-користувача>.github.io/ua-nav/`

### Cloudflare Pages
1. Консоль Cloudflare → **Workers & Pages → Create → Pages → Connect to Git**
2. Оберіть цей репозиторій; Framework preset: **None**
3. Build command залиште порожнім; Build output directory: `/`
4. Натисніть **Save and Deploy** та відкрийте виданий домен `*.pages.dev`
5. Також працює **Direct Upload** — завантажте теку з `index.html`

### Netlify
1. [app.netlify.com](https://app.netlify.com/) → **Add new site → Import an existing project**, підключіть Git-репозиторій
2. Build command залиште порожнім; Publish directory: `.`
3. Натисніть **Deploy site**; або перетягніть теку з `index.html` на [app.netlify.com/drop](https://app.netlify.com/drop)

### Vercel
1. [vercel.com](https://vercel.com/) → **Add New… → Project**, імпортуйте Git-репозиторій
2. Framework Preset: **Other**; Build Command залиште порожнім; Output Directory: `.`
3. Натисніть **Deploy** та відкрийте виданий домен `*.vercel.app`

### Інші статичні хостинги / власний сервер
- Об'єктне сховище (Alibaba OSS, Tencent COS, AWS S3 тощо) або CDN: завантажте `index.html` і увімкніть статичний веб-хостинг
- Nginx / Apache / Caddy: покладіть `index.html` у корінь сайту (або будь-який підкаталог) — додаткове налаштування не потрібне
- На жодній платформі не треба встановлювати залежності; без зовнішніх запитів сторінка працює й офлайн

## 🎨 Філософія дизайну

### Система кольорів
- **Кольори теми**: синій (#0057B7) та жовтий (#FFD700) прапора України — ніч над Дніпром і золоті лани пшениці
- **Фон нічного неба**: шари глибокого синього (#021029, #041736, #062150) для комфортного читання
- **Акценти**: золото пшениці (#FFD447 / #FFE57A) та слонова кістка (#FFF6DC) для заголовків, медальйонів і підсвітки при наведенні

### Дизайн взаємодії
- **Ефекти наведення**: Картки мають легкий рух вгору та ефекти тіні при наведенні
- **Перехід кольорів**: Плавний перехід кольорів для іконок та тексту при наведенні
- **Візуальний зворотній зв'язок**: Активний стан панелі навігації має очевидну візуальну відмінність

## 🌍 Сумісність браузерів

- ✅ Chrome / Edge 104+
- ✅ Firefox 97+
- ✅ Safari 15.4+
- ✅ Мобільні браузери (iOS Safari 15.4+, Chrome Mobile)
- ℹ️ Сучасні CSS-можливості (позиціонування якорів, контейнерні запити `scroll-state`, анімації прокрутки) працюють у підтримуваних браузерах і автоматично деградують в інших; сторінка повністю доступна й без JS

## 📱 Адаптивна верстка

- Адаптивна сітка (`auto-fill` + `minmax()`) змінює кількість колонок за доступною шириною
- Заголовки та шрифт карток плавно масштабуються через `clamp()`; базовий розмір шрифту не фіксується
- Навігація переноситься автоматично, а `scroll-padding-top` не дає їй перекривати цілі якорів

## 🔧 Налаштування

### Зміна кольорової теми
Токени теми зібрані в `:root` файлу `src/style.css` (базова палітра → семантичні змінні):

```css
:root {
  --flag-blue: #0057b7;       /* синій прапора України */
  --flag-yellow: #ffd700;     /* жовтий прапора України */
  --bg: var(--blue-850);      /* фон степу вночі #062150 */
  --bg-deep: var(--blue-900); /* глибше нічне небо #041736 */
  --gold: var(--gold-400);    /* золото пшениці #ffd447 */
  --text: var(--sky-50);      /* основний текст #eef2fb */
}
```

Після змін виконайте `python3 scripts/build.py`, щоб перебудувати `index.html`.

### Додавання або редагування сайтів
1. Додайте/видаліть записи (`title` / `href` / `icon`) у масиві `sites` відповідної категорії в `src/sites.json`
2. Для нової іконки додайте відповідний `<symbol id="icon-…">` у `src/sprite.svg` (значення `icon` без `#`)
3. Виконайте `python3 scripts/build.py && python3 scripts/check.py`
4. Кількість категорій і сайтів перевіряється скриптами збірки; за потреби оновіть `scripts/build.py`, `scripts/check.py` та `scripts/verify.py`

## 🤝 Настанови щодо внеску

Ласкаво просимо надсилати Issues та Pull Requests для покращення цього проекту!

1. Форкніть це сховище
2. Створіть гілку функції (`git checkout -b feature/AmazingFeature`)
3. Здійсніть коміт змін (`git commit -m 'Add some AmazingFeature'`)
4. Відправте в гілку (`git push origin feature/AmazingFeature`)
5. Відкрийте Pull Request

## 📄 Ліцензія

Цей проект використовує ліцензію MIT — дивіться файл [LICENSE](LICENSE) для деталей. Іконки — Font Awesome Free 7.3.1 (CC BY 4.0); шрифт Cormorant Garamond — SIL OFL 1.1 (див. `src/fonts/OFL.txt`).

## 🇺🇦 Підтримка України - Засудження російської агресії

Ми твердо підтримуємо український народ у опорі російській агресії. Як проект з відкритим кодом, ми засуджуємо незаконне вторгнення Росії в Україну та воєнні злочини.

### Наша позиція
- **Підтримка українського суверенітету**: Україна є незалежною суверенною державою з правом визначати свою долю
- **Засудження агресивної війни**: Вторгнення Росії в Україну порушує міжнародне право та Статут ООН
- **Підтримка українського народу**: Виражаємо найглибші співчуття українському народу, який страждає від війни
- **Заклик до миру**: Підтримуємо досягнення справедливих мирних рішень через дипломатичні канали

### Заклик до дії
- Слідкуйте за ситуацією в Україні, підтримуйте міжнародну гуманітарну допомогу
- Засуджуйте воєнні злочини, підтримуйте міжнародні трибунали у притягненні військових злочинців до відповідальності
- Поширюйте правду, протидійте воєнній пропаганді та дезінформації

## 🙏 Подяки

- **Український народ**: Вшановуємо хоробрий український народ, який проявляє надзвичайну мужність та витривалість у захисті своєї батьківщини
- **Українська армія**: Вшановуємо героїчні Збройні сили України, які захищають національний суверенітет
- **Міжнародна спільнота**: Дякуємо всім країнам та народам, які підтримують Україну
- **Спільнота відкритого коду**: Дякуємо всім учасникам проектів з відкритим кодом
- **Дизайнерське натхнення**: Натхненні багатьма відмінними сайтами навігації

## 📞 Зв'язатися з нами

Якщо у вас є запитання чи пропозиції, зв'яжіться з нами через:
- GitHub Issues: [Надіслати проблему](https://github.com/bbylw3/ua-nav/issues)

---

<div align="center">
  <p><strong>🇺🇦 Слава Україні! 🇺🇦</strong></p>
  <p>Glory to Ukraine! | Слава Україні!</p>
</div>
