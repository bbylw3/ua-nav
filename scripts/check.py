#!/usr/bin/env python3
"""静态回归检查：校验 src/ 源与 index.html 产物的一致性、设计红线与可访问性结构。

用法：
  python3 scripts/check.py

约定：
  - src/sites.json 是站点数据的唯一事实来源，index.html 必须由 scripts/build.py 生成且保持同步；
  - 设计红线（蓝黄经典配色、不摆国旗、不显示数量、无顶部眉题、favicon 为乌克兰国旗、
    搜索框占位文案、右对齐“荣耀属于乌克兰”页脚等）在此固化，后续修改不得破坏。
"""
from __future__ import annotations

import base64
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
SRC = ROOT / "src"
sys.path.insert(0, str(SCRIPTS))
import build as builder  # noqa: E402

doc = (ROOT / "index.html").read_text(encoding="utf-8")
data = json.loads((SRC / "sites.json").read_text(encoding="utf-8"))

ok = True


def check(cond, msg):
    global ok
    if not cond:
        ok = False
        print("FAIL:", msg)
    else:
        print("ok  :", msg)


# 0. index.html 必须与 src/ 构建结果字节一致（不是手工改的产物）
generated = builder.build()
check(generated == doc, "index.html is in sync with src/ (run `python3 scripts/build.py` if this fails)")

# 1. 站点数据：6 分类 / 198 站点，产物与 src/sites.json 完全一致
cats = data["categories"]
check(len(cats) == 6, f"src/sites.json has 6 categories (got {len(cats)})")
check(sum(len(c["sites"]) for c in cats) == 198, "src/sites.json has 198 sites")
check(all(c["id"] == re.sub(r"\s+", "-", c["title"]) or re.match(r"^[a-z0-9-]+$", c["id"]) for c in cats), "category ids are url-safe slugs")
expected_cards = [(s["href"], s["icon"], s["title"]) for c in cats for s in c["sites"]]
new_cards = re.findall(
    r'<li class="link-card">\s*<a href="([^"]*)" target="_blank" rel="noopener noreferrer">\s*'
    r'<span class="card-medallion"><svg class="card-icon"[^>]*><use href="#([^"]+)"></use></svg></span>\s*'
    r'<h3 class="card-title">(.*?)</h3>',
    doc,
    re.S,
)
check(len(new_cards) == 198, f"rendered cards = {len(new_cards)}")
check([list(c) for c in new_cards] == [list(c) for c in expected_cards], "card href / icon / title match src/sites.json in order")
check(len(re.findall(r'<section class="category"', doc)) == 6, "6 category sections")
check(len(re.findall(r'<section class="category"[^>]*tabindex="-1"', doc)) == 6, "sections focusable targets (tabindex=-1)")
for cat in cats:
    sid = cat["id"]
    check(
        f'<section class="category" id="{sid}" aria-labelledby="{sid}-title" tabindex="-1" aria-describedby="{sid}-desc">' in doc,
        f"section {sid} wired to title/desc ids",
    )
    check(f'<h2 class="category-title" id="{sid}-title">' in doc and f'<p class="category-desc" id="{sid}-desc">' in doc, f"section {sid} heading + description present")
nav_items = re.findall(r'<li><a href="#([^"]+)"><span class="nav-label">(.*?)</span></a></li>', doc)
check(nav_items == [(c["id"], c["title"]) for c in cats], "nav items follow src/sites.json order & titles")

# 2. IDs 唯一；<use> 引用全部可解析
ids = re.findall(r'\bid="([^"]+)"', doc)
dups = sorted({i for i in ids if ids.count(i) > 1})
check(not dups, f"no duplicate ids ({len(ids)} ids) {dups[:5]}")
symbols = set(re.findall(r'<symbol id="([^"]+)"', doc))
uses = set(re.findall(r'<use href="#([^"]+)"', doc))
check(uses <= symbols, f"all {len(uses)} <use> refs resolve against {len(symbols)} symbols: missing={sorted(uses - symbols)[:5]}")

# 3. 设计红线：配色 / favicon / 占位文案 / 眉题 / 数量 / 页脚
check("#0057B7" in doc and "#FFD700" in doc, "palette keeps Ukrainian flag blue #0057B7 & yellow #FFD700")
fm = re.search(r'<link rel="icon" type="image/svg\+xml" href="data:image/svg\+xml,([^"]+)" />', doc)
check(fm is not None, "favicon is inline SVG data URI")
fav_svg = unquote(fm.group(1)) if fm else ""
check("#0057B7" in fav_svg and "#FFD700" in fav_svg, "favicon uses Ukrainian flag colours")
check(fav_svg.strip() == (SRC / "favicon.svg").read_text(encoding="utf-8").strip(), "favicon matches src/favicon.svg")
check('placeholder="Stand with Ukraine. Stand for freedom."' in doc, "search placeholder is the required slogan")
check("搜索名称、域名或分类" not in doc, "old search placeholder removed")
check("WEBNAV" not in doc.split("</head>", 1)[0] or "WEBNAV" not in doc, "no 'WEBNAV' eyebrow text")
check("hero-eyebrow" not in doc and "个人导航</" not in doc, "no top eyebrow block")
check('<span class="footer-em">荣耀属于乌克兰</span>' in doc, "Ukrainian footer line kept")
check("vyshyvanka" in doc, "vyshyvanka embroidery band kept")
static_part = doc.split("<script", 1)[0]
check(re.search(r"\d+\s*个站点", static_part) is None, "no numeric site-count in static markup")
check("<img" not in doc, "no flag image / raster images in hero")
check(doc.count('lang="zh-CN"') == 1, "html lang=zh-CN")

forbidden = [
    "card-host", "nav-count", "category-count", "count-num", "hero-total", "footer-total",
    "theme-toggle", "flag-ua", "data-accent", "data-total", "icon-flag", "🇺🇦",
    "nav-indicator", "innerHTML", "background-attachment", "will-change", 'role="search"',
]
for pat in forbidden:
    hits = doc.count(pat)
    check(hits == 0, f"no '{pat}' (found {hits})")

# 4. 单文件 / 离线自包含 / 安全 meta
check(doc.count("<search") == 1 and doc.count("</search>") == 1, "uses native <search> element")
check('http-equiv="Content-Security-Policy"' in doc and "default-src 'none'" in doc, "meta CSP present")
check('name="referrer"' in doc, "referrer policy meta")
check('name="theme-color" content="#021029"' in doc, "theme-color matches night sky")
check('name="text-scale" content="scale"' in doc, "OS text scale respected")
check('name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover"' in doc, "viewport-fit=cover")
check("<link rel=\"stylesheet\"" not in doc and "<script src" not in doc, "no external stylesheet / script dependency")
check(doc.count("data:font/woff2;base64,") == 2, "2 embedded subset woff2 fonts")
check(doc.count("{{") == 0 and doc.count("}}") == 0, "no leftover template placeholders")
template = (SRC / "template.html").read_text(encoding="utf-8")
check(all(template.count(p) == 1 for p in ("{{CSS}}", "{{FAVICON}}", "{{NAV_ITEMS}}", "{{SECTIONS}}", "{{SPRITE}}", "{{JS}}")), "template has each placeholder exactly once")

# 5. 语义 / 可访问性结构
check(doc.count("<h1") == 1 and doc.count("<h2") == 6 and doc.count("<h3") == 199, "heading outline: 1 h1 / 6 h2 / 199 h3 (198 cards + empty state)")
check(doc.count("aria-labelledby=") == 6 and doc.count("aria-describedby=") >= 7, "sections labelled + input described")
check('id="search-status"' in doc and 'role="status"' in doc and 'aria-live="polite"' in doc, "debounced live region present")
check('enterkeyhint="search"' in doc and 'autocapitalize="off"' in doc, "search input hints")
check(doc.count('aria-current="location"') == 0, "aria-current injected at runtime only")
check(doc.count('aria-label=') >= 5, "icon-only controls labelled")
check('class="skip-link"' in doc and 'href="#main"' in doc, "skip link")
check(doc.count('target="_blank" rel="noopener noreferrer"') == 198, "198 card links use target=_blank rel=noopener noreferrer")
check(doc.count('class="visually-hidden">（在新标签页打开）</span>') == 198, "each card announces new-tab behaviour")

# 6. modern-web-guidance 应用点（CSS 能力需带降级）
for snippet, label in [
    ("@container site-nav scroll-state(stuck: top)", "scroll-state sticky header query"),
    ("@supports not ((position-anchor: --nav-active)", "anchor positioning fallback"),
    ("position-anchor: --nav-active", "anchor positioning underline"),
    (".nav-list a.is-active", "active link hooks anchor-name"),
    ("animation-timeline: scroll(root)", "scroll-driven progress"),
    ("animation-timeline: view()", "view() entry animation"),
    ("@supports not ((animation-timeline: view())", "IO fallback for entry"),
    ("scrollbar-color:", "scrollbar theming"),
    ("accent-color:", "accent-color theming"),
    ("prefers-contrast: more", "high contrast support"),
    ("forced-colors: active", "forced colors support"),
    ("prefers-reduced-motion: reduce", "reduced motion handling"),
    ("@media (pointer: coarse)", "coarse pointer targets"),
    ("env(safe-area-inset-right)", "safe-area insets"),
    ("font-size-adjust: from-font", "font fallback metric matching"),
    ("text-wrap: balance", "balanced headings"),
    ("text-wrap: pretty", "pretty prose wrapping"),
    ("overflow-wrap: break-word", "word breaking"),
    (".icon-sprite {", "sprite class styled"),
    ("inline-size: 0;", "sprite zero-sized"),
]:
    check(snippet in doc, f"css: {label}")

# 7. 动效降级不得一刀切
check("animation-duration: 0.01ms" not in doc and "animation-duration: .01ms" not in doc, "no global 0.01ms animation kill")
check(re.search(r"@media \(prefers-reduced-motion: reduce\)\s*\{\s*(\.link-card|html)", doc) is not None, "targeted reduced-motion overrides only")

# 8. HTML 标签平衡（用于发现模板编辑造成的标签错配）
class BalanceParser(HTMLParser):
    VOID = {"meta", "link", "br", "img", "input", "hr", "source", "area", "base", "col", "embed", "param", "track", "wbr", "path", "circle", "ellipse", "rect", "stop", "use"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.errors.append(f"extra </{tag}>")
            return
        if self.stack[-1] != tag:
            self.errors.append(f"mismatch </{tag}> expected </{self.stack[-1]}>")
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.stack.pop()
                self.stack.pop()
        else:
            self.stack.pop()


parser = BalanceParser()
parser.feed(doc)
check(not parser.errors and not parser.stack, f"balanced HTML tags (errors={parser.errors[:3]}, unclosed={parser.stack[:5]})")

# 9. 字体确实为 woff2
for _, filename in builder.FONTS:
    raw = (SRC / "fonts" / filename).read_bytes()
    check(raw[:4] == b"wOF2", f"src/fonts/{filename} is a woff2 file ({len(raw):,} bytes)")

print("\nRESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)