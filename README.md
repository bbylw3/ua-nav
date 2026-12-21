# WebNav Hub · Ніч над степом（草原夜色）

乌克兰主题的个人导航站：**单文件 `index.html` 交付，仓库内按「数据 / 模板 / 样式 / 脚本 / 校验」分源维护**。

- **设计**：乌克兰国旗的经典蓝黄（`#0057B7` / `#FFD700`）化作第聂伯河夏夜与金色麦田——星空、落日余晖、丘陵剪影、麦穗与刺绣纹样。卡片配色、悬停聚光与徽章均围绕蓝金展开。
- **内容**：6 个分类、162 个站点（AI 搜索、社交媒体、实用工具、科技资讯、云存储、电子邮箱）。
- **交互**：实时搜索过滤（`/`、`Ctrl/⌘+K` 聚焦，`Enter` 打开首个匹配，`Esc` 清空）、滚动高亮导航、随机探索、回到顶部、响应式网格。
- **产物**：`index.html` 自包含（CSS / JS / SVG sprite / 子集化字体全部内联，CSP `default-src 'none'`），无外部请求，可直接静态托管或本地双击打开。

## 项目结构

```
ua-nav/
├── index.html              # 构建产物（唯一部署文件；不要手改）
├── src/
│   ├── sites.json          # 唯一数据源：站点信息 + 分类/站点（title / href / icon）
│   ├── template.html       # 页面骨架（含 {{CSS}} 等 6 个占位符）
│   ├── style.css           # 样式（设计 token + 组件 + 媒体/降级规则）
│   ├── app.js              # 交互脚本（原生 ES module，无依赖）
│   ├── sprite.svg          # 内联 SVG sprite（Font Awesome 符号 + 手绘符号）
│   ├── favicon.svg         # 乌克兰国旗 favicon
│   └── fonts/              # 子集化 Cormorant Garamond woff2 + OFL 许可证
├── scripts/
│   ├── build.py            # src/ → index.html（纯标准库、确定性构建）
│   ├── check.py            # 静态回归检查（数据一致性、设计红线、a11y、构建同步）
│   └── verify.py           # 真实浏览器运行时验证（Playwright + Chromium）
├── AGENTS.md               # 给 AI 维护者的操作手册（先读这个）
├── LICENSE                 # MIT
└── README.md
```

## 修改与构建

```bash
# 只改站点条目：编辑 src/sites.json 的 categories[].sites（title / href / icon）
# 改样式 / 交互 / 结构：编辑 src/style.css、src/app.js、src/template.html 等

python3 scripts/build.py     # 重新生成 index.html
python3 scripts/check.py     # 静态回归：必须 PASS
python3 scripts/verify.py    # 运行时验证：需要 playwright + Chromium（CHROME_PATH 可指定）
```

`index.html` 是构建产物，不要直接编辑——`check.py` 会重算构建并与 `index.html` 逐字节比对，防止产物与源码脱节。

## 技术要点

- **纯 HTML5 + CSS3 + 原生 JS**：零运行时依赖、零构建工具链（只需 Python 3.10+ 标准库）。
- **渐进增强**：无 JS 仍可完整浏览与点击；核心内容不依赖脚本。
- **现代 CSS，逐项降级**：
  - CSS 锚点定位（`position-anchor` / `anchor()`）绘制导航下划线，不支持时退化为静态下划线；
  - `@container scroll-state(stuck: top)` 驱动吸顶导航变色与回顶按钮显隐，带 `@supports` 回退；
  - 滚动驱动动画：顶部进度条 `scroll(root)`、卡片入场 `view()`，并提供 `@supports` + IntersectionObserver 兜底；
  - `prefers-reduced-motion` / `prefers-contrast` / `forced-colors` / `pointer: coarse` 逐项适配。
- **可访问性**：原生 `<search>`、跳至主内容链接、清晰的 h1/h2/h3 大纲、`aria-live` 去抖播报、IME 组合输入保护、外链新标签提示、可见焦点环、44px 粗指针目标。
- **性能**：单文件约 249 KB；Cormorant Garamond 子集化后约 11 KB/款并以 base64 内嵌；SVG sprite 零布局占位；图片零请求。

## 浏览器兼容

面向现代常青浏览器（Chrome / Edge / Firefox / Safari 近期版本）。高级 CSS 能力均有回退，不支持时页面仍完整可用；旧浏览器只会失去部分动效与吸顶样式细节。

## 许可证与致谢

- 站点代码：[MIT](LICENSE)
- 图标：[Font Awesome Free 7.3.1](https://fontawesome.com/)（图标 CC BY 4.0，见 `src/sprite.svg` 顶部注释）
- 字体：Cormorant Garamond（SIL Open Font License 1.1，见 `src/fonts/OFL.txt`）

> 给 AI 维护者：动手前请先读 [`AGENTS.md`](AGENTS.md)——其中记录了设计红线、数据流、校验流程与已否决的方案。

Слава Україні!