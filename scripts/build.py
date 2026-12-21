#!/usr/bin/env python3
"""构建 WebNav Hub 的单文件产物 index.html。

输入（全部位于 src/，属于本仓库的唯一事实来源）：
  src/sites.json      站点数据：站点信息 + 6 个分类及各站点（title / href / icon）
  src/template.html   页面骨架，含 {{CSS}} {{FAVICON}} {{NAV_ITEMS}} {{SECTIONS}} {{SPRITE}} {{JS}} 占位符
  src/style.css       样式
  src/app.js          行为脚本
  src/sprite.svg      内联 SVG 图标 sprite（Font Awesome 符号 + 手绘符号）
  src/favicon.svg     favicon（乌克兰国旗）
  src/fonts/*.woff2   已子集化的 Cormorant Garamond 字体（构建时 base64 内嵌）

输出：仓库根目录的 index.html（单文件、自包含、确定性：同一输入必得同一字节输出）。

用法：
  python3 scripts/build.py
"""
from __future__ import annotations

import base64
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT / "index.html"

EXPECTED_CATEGORIES = 6
EXPECTED_SITES = 198

FONTS = [
    ("normal", "cormorant-600.woff2"),
    ("italic", "cormorant-600-italic.woff2"),
]
PLACEHOLDERS = ("{{CSS}}", "{{FAVICON}}", "{{NAV_ITEMS}}", "{{SECTIONS}}", "{{SPRITE}}", "{{JS}}")
CATEGORY_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ICON_REF_RE = re.compile(r"^icon-[a-z0-9-]+$")
HREF_RE = re.compile(r"^https?://")


def fail(message: str) -> None:
    print(f"BUILD FAILED: {message}", file=sys.stderr)
    raise SystemExit(1)


def indent(text: str, prefix: str) -> str:
    """按行缩进（空行保持为空，与模板缩进风格一致）。"""
    return "\n".join((prefix + line) if line.strip() else "" for line in text.split("\n"))


def load_sites() -> tuple[dict, list[dict]]:
    data = json.loads((SRC / "sites.json").read_text(encoding="utf-8"))
    site = data.get("site", {})
    categories = data.get("categories", [])
    if len(categories) != EXPECTED_CATEGORIES:
        fail(f"src/sites.json 期望 {EXPECTED_CATEGORIES} 个分类，实际 {len(categories)}")
    seen_ids: set[str] = set()
    total = 0
    for cat in categories:
        cid = cat.get("id", "")
        if not CATEGORY_ID_RE.match(cid) or cid in seen_ids:
            fail(f"分类 id 非法或重复: {cid!r}")
        seen_ids.add(cid)
        if not cat.get("title", "").strip() or not cat.get("desc", "").strip():
            fail(f"分类 {cid} 缺少 title/desc")
        sites = cat.get("sites", [])
        if not isinstance(sites, list) or not sites:
            fail(f"分类 {cid} 的 sites 为空或不是数组")
        for idx, item in enumerate(sites):
            where = f"{cid}.sites[{idx}]"
            title, href, icon = item.get("title", ""), item.get("href", ""), item.get("icon", "")
            if not (isinstance(title, str) and title.strip()):
                fail(f"{where}: title 为空")
            if not (isinstance(href, str) and HREF_RE.match(href)):
                fail(f"{where}: href 必须是 http(s) 链接: {href!r}")
            if not (isinstance(icon, str) and ICON_REF_RE.match(icon)):
                fail(f"{where}: icon 非法: {icon!r}")
        total += len(sites)
    if total != EXPECTED_SITES:
        fail(f"src/sites.json 期望 {EXPECTED_SITES} 个站点，实际 {total}")
    return site, categories


def check_symbols(categories: list[dict], sprite: str) -> None:
    symbols = set(re.findall(r'<symbol id="([^"]+)"', sprite))
    used = {"icon-diamond"}
    for cat in categories:
        for item in cat["sites"]:
            used.add(item["icon"])
    missing = sorted(used - symbols)
    if missing:
        fail(f"以下图标在 src/sprite.svg 中不存在: {missing}")


def render_nav(categories: list[dict]) -> str:
    lines = []
    for cat in categories:
        cid = html.escape(cat["id"], quote=True)
        title = html.escape(cat["title"], quote=False)
        lines.append(f'          <li><a href="#{cid}"><span class="nav-label">{title}</span></a></li>')
    return "\n".join(lines)


def render_sections(categories: list[dict]) -> str:
    sections = []
    for cat in categories:
        cid = cat["id"]
        hid = f"{cid}-title"
        did = f"{cid}-desc"
        title = html.escape(cat["title"], quote=False)
        desc = html.escape(cat["desc"], quote=False)
        cards = []
        for item in cat["sites"]:
            href = html.escape(item["href"], quote=True)
            icon = html.escape(item["icon"], quote=True)
            name = html.escape(item["title"], quote=False)
            cards.append(
                '        <li class="link-card">\n'
                f'          <a href="{href}" target="_blank" rel="noopener noreferrer">\n'
                f'            <span class="card-medallion"><svg class="card-icon" aria-hidden="true" focusable="false"><use href="#{icon}"></use></svg></span>\n'
                f'            <h3 class="card-title">{name}</h3>\n'
                '            <span class="visually-hidden">（在新标签页打开）</span>\n'
                '          </a>\n'
                '        </li>'
            )
        sections.append(
            f'    <section class="category" id="{cid}" aria-labelledby="{hid}" tabindex="-1" aria-describedby="{did}">\n'
            '      <div class="category-head">\n'
            '        <div class="category-title-row">\n'
            '          <svg class="category-mark" aria-hidden="true" focusable="false"><use href="#icon-diamond"></use></svg>\n'
            f'          <h2 class="category-title" id="{hid}">{title}</h2>\n'
            '          <span class="category-line" aria-hidden="true"></span>\n'
            '        </div>\n'
            f'        <p class="category-desc" id="{did}">{desc}</p>\n'
            '      </div>\n'
            '      <ul class="link-grid">\n'
            + "\n".join(cards)
            + "\n      </ul>\n"
            "    </section>"
        )
    return "\n".join(sections)


def render_font_faces() -> str:
    blocks = []
    for style, filename in FONTS:
        data = (SRC / "fonts" / filename).read_bytes()
        b64 = base64.b64encode(data).decode("ascii")
        blocks.append(
            "@font-face {\n"
            '  font-family: "Cormorant Garamond";\n'
            f"  font-style: {style};\n"
            "  font-weight: 600;\n"
            "  font-display: swap;\n"
            f'  src: url(data:font/woff2;base64,{b64}) format("woff2");\n'
            "}\n"
        )
    return "".join(blocks)


def render_favicon() -> str:
    svg = (SRC / "favicon.svg").read_text(encoding="utf-8").strip()
    if "#0057B7" not in svg or "#FFD700" not in svg:
        fail("src/favicon.svg 应使用乌克兰国旗色 #0057B7 / #FFD700")
    return "data:image/svg+xml," + quote(svg, safe="")


def build() -> str:
    site, categories = load_sites()
    template = (SRC / "template.html").read_text(encoding="utf-8")
    style = (SRC / "style.css").read_text(encoding="utf-8").rstrip("\n")
    script = (SRC / "app.js").read_text(encoding="utf-8").rstrip("\n")
    sprite = (SRC / "sprite.svg").read_text(encoding="utf-8").rstrip("\n")

    check_symbols(categories, sprite)

    css = render_font_faces() + style
    replacements = {
        "{{CSS}}": indent(css, "    "),
        "{{FAVICON}}": render_favicon(),
        "{{NAV_ITEMS}}": render_nav(categories),
        "{{SECTIONS}}": render_sections(categories),
        "{{SPRITE}}": sprite,  # 原样内嵌（sprite 文件本身带输出所需缩进）
        "{{JS}}": indent(script, "    "),
    }
    doc = template
    for key in PLACEHOLDERS:
        if doc.count(key) != 1:
            fail(f"src/template.html 中占位符 {key} 应恰好出现一次")
        doc = doc.replace(key, replacements[key])
    leftover = re.findall(r"\{\{[A-Z_]+\}\}", doc)
    if leftover:
        fail(f"模板中仍有未替换的占位符: {leftover}")

    # 用数据里的站点信息覆盖 head 描述（保持 src/sites.json 为唯一文案来源）
    desc = html.escape(site.get("description", ""), quote=True)
    if desc:
        doc, n = re.subn(r'(<meta name="description" content=")[^"]*(" />)', lambda m: m.group(1) + desc + m.group(2), doc, count=1)
        if n != 1:
            fail("模板中找不到 description meta")

    h3_count = doc.count('<h3 class="card-title">')
    if h3_count != EXPECTED_SITES:
        fail(f"生成结果中卡片标题数 {h3_count} != {EXPECTED_SITES}")
    return doc


def main() -> None:
    doc = build()
    OUT.write_text(doc, encoding="utf-8")
    digest = hashlib.sha256(doc.encode("utf-8")).hexdigest()
    print(f"built {OUT.relative_to(ROOT)}: {len(doc.encode('utf-8')):,} bytes, {doc.count(chr(10)) + 1} lines, sha256={digest[:16]}…")


if __name__ == "__main__":
    main()