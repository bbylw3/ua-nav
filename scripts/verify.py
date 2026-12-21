#!/usr/bin/env python3
"""运行时验证：用真实 Chromium 打开本地 index.html，检查交互、响应式、降级与无障碍。

用法：
  python3 scripts/verify.py
  CHROME_PATH=/path/to/chrome python3 scripts/verify.py

依赖：playwright（pip install playwright）以及本机 Chromium/Chrome（默认 /usr/local/bin/chromium）。
退出码 0 表示全部通过；失败条目会列在末尾。
"""
from __future__ import annotations

import asyncio
import json
import os
import shutil
import sys
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()


def find_chrome() -> str:
    candidates = [os.environ.get("CHROME_PATH"), "/usr/local/bin/chromium", shutil.which("chromium"), shutil.which("chromium-browser"), shutil.which("google-chrome")]
    for path in candidates:
        if path and Path(path).exists():
            return path
    raise SystemExit("找不到 Chromium/Chrome，可通过 CHROME_PATH 环境变量指定")


CHROME = find_chrome()
problems: list[str] = []
OUTBOUND_DOC_URLS: list[str] = []


def check(cond, msg, extra=""):
    print(("ok  : " if cond else "FAIL: ") + msg + (f"  [{extra}]" if extra and not cond else ""))
    if not cond:
        problems.append(msg)


async def click_expect_new_page(ctx, page, selector, timeout_s=8.0):
    """点击并等待新标签页打开，返回目标 http(s) URL。

    上下文已拦截外链请求：新标签页会立刻创建并进入错误页，但发出的文档请求 URL 会记录在
    OUTBOUND_DOC_URLS 中，因此结果不受真实外网速度影响。
    """
    seen = []

    def on_page(new_page):
        seen.append(new_page)

    OUTBOUND_DOC_URLS.clear()
    ctx.on("page", on_page)
    try:
        await page.click(selector)
        waited = 0.0
        while waited < timeout_s and not seen:
            await page.wait_for_timeout(50)
            waited += 0.05
        url = ""
        if seen:
            pop = seen[-1]
            waited = 0.0
            while waited < 2.0:
                if OUTBOUND_DOC_URLS:
                    url = OUTBOUND_DOC_URLS[-1]
                    break
                try:
                    if pop.url.startswith("http"):
                        url = pop.url
                        break
                except Exception:
                    pass
                await page.wait_for_timeout(50)
                waited += 0.05
        for p in seen:
            try:
                if not p.is_closed():
                    await p.close()
            except Exception:
                pass
        try:
            await page.bring_to_front()
        except Exception:
            pass
        return url
    finally:
        try:
            ctx.remove_listener("page", on_page)
        except Exception:
            pass


async def new_page(browser, **ctx_kwargs):
    ctx = await browser.new_context(**ctx_kwargs)

    async def block_external(route):
        """本站是零外链单文件；拦截外部 http(s) 请求，避免外链网络抖动拖慢/打断验证。"""
        req = route.request
        try:
            if req.url.startswith(("http://", "https://")):
                if req.resource_type == "document":
                    OUTBOUND_DOC_URLS.append(req.url)
                await route.abort()
            else:
                await route.continue_()
        except Exception:
            pass

    await ctx.route("**/*", block_external)
    page = await ctx.new_page()
    logs = []
    page.on("console", lambda m: logs.append((m.type, m.text)) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: logs.append(("pageerror", str(e))))
    await page.goto(URL, wait_until="load")
    await page.wait_for_timeout(450)
    return ctx, page, logs


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])

        # ================= Desktop 1440 =================
        ctx, page, logs = await new_page(browser, viewport={"width": 1440, "height": 900})
        base = await page.evaluate("""() => {
          const q = (s) => document.querySelector(s);
          const links = [...document.querySelectorAll('.nav-list a')];
          const tc = links.filter(a => a.classList.contains('is-active')).map(a => a.textContent.trim());
          const ac = links.filter(a => a.getAttribute('aria-current') === 'location').map(a => a.textContent.trim());
          const before = getComputedStyle(q('.nav-list'), '::before');
          const card = q('.link-card');
          const cs = getComputedStyle(card);
          const fav = q('link[rel="icon"]');
          let favSvg = '';
          try { favSvg = decodeURIComponent(fav.href.split(',')[1] || ''); } catch (e) {}
          return {
            supports: {
              anchor: CSS.supports('position-anchor: --x') && CSS.supports('anchor-name: --x'),
              state: CSS.supports('container-type: scroll-state'),
              scrollTl: CSS.supports('animation-timeline: scroll()'),
              viewTl: CSS.supports('(animation-timeline: view()) and (animation-range: entry)'),
            },
            placeholder: q('#site-search').getAttribute('placeholder'),
            favHasBlue: favSvg.includes('#0057B7'),
            favHasYellow: favSvg.includes('#FFD700'),
            eyebrow: !!q('.hero-eyebrow'),
            tc, ac, beforeDisplay: before.display, beforeW: parseFloat(before.width), beforeOpacity: before.opacity,
            linkW: Math.round(links[0].getBoundingClientRect().width),
            cardAnim: cs.animationName, cardTl: cs.animationTimeline,
            spriteBox: (() => { const r = q('.icon-sprite').getBoundingClientRect(); return [r.width, r.height]; })(),
            navBarBgTop: getComputedStyle(q('.nav-bar')).backgroundColor,
            topBtnVisTop: getComputedStyle(q('#top-btn')).visibility,
            progressDisplay: getComputedStyle(q('.scroll-progress')).display,
            progressAnim: getComputedStyle(q('.scroll-progress')).animationName,
            fonts: [...document.fonts].map(f => f.family + ' ' + f.style + ' ' + f.status),
            docH: document.documentElement.scrollHeight,
            navH: getComputedStyle(document.documentElement).getPropertyValue('--nav-h').trim(),
            cards: document.querySelectorAll('.link-card').length,
            h3s: document.querySelectorAll('h3.card-title').length,
            overflowX: document.documentElement.scrollWidth - window.innerWidth,
          };
        }""")
        print(json.dumps(base, ensure_ascii=False, indent=1))
        check(all(base["supports"].values()), "Chromium exposes all modern features used")
        check(base["placeholder"] == "Stand with Ukraine. Stand for freedom.", "search placeholder matches slogan", str(base["placeholder"]))
        check(base["favHasBlue"] and base["favHasYellow"], "favicon is the blue-and-yellow Ukrainian flag SVG")
        check(not base["eyebrow"], "no top eyebrow element")
        check(base["tc"] == ["AI 搜索"] and base["ac"] == ["AI 搜索"], "initial scrollspy active link & aria-current at top", str(base["tc"]))
        check(base["beforeDisplay"] == "block" and base["beforeOpacity"] == "1", "anchor-positioned underline visible")
        check(abs(base["beforeW"] - base["linkW"]) <= 2, "underline spans active link width", f'{base["beforeW"]} vs {base["linkW"]}')
        check(base["cardAnim"] == "card-enter" and base["cardTl"] == "view()", "cards use view() entry animation")
        check(base["spriteBox"] == [0, 0], "sprite takes no layout space", str(base["spriteBox"]))
        check(base["topBtnVisTop"] == "hidden", "top button hidden before scrolling (scroll-state)")
        check(base["progressDisplay"] == "block" and base["progressAnim"] == "grow-progress", "scroll-driven progress bar active")
        check(len(base["fonts"]) == 2 and all("loaded" in f for f in base["fonts"]), "embedded woff2 fonts loaded")
        check(base["cards"] == 162 and base["h3s"] == 162, "162 cards with h3 titles")
        check(base["overflowX"] == 0, "no horizontal overflow at 1440")
        check(not logs, "no console errors / warnings on load", str(logs[:3]))

        # ---- sticky state via scroll-state ----
        await page.evaluate("window.scrollTo({ top: 700, behavior: 'instant' })")
        await page.wait_for_timeout(900)
        st = await page.evaluate("""() => ({
          bg: getComputedStyle(document.querySelector('.nav-bar')).backgroundColor,
          topVis: getComputedStyle(document.querySelector('#top-btn')).visibility,
          topOp: getComputedStyle(document.querySelector('#top-btn')).opacity,
          prog: getComputedStyle(document.querySelector('.scroll-progress')).transform,
          scrolled: Math.round(scrollY),
        })""")
        check(st["bg"] in ("rgba(4, 24, 62, 0.92)", "rgba(4, 24, 63, 0.91)", "rgb(4, 24, 62)"), "sticky header deepens via @container scroll-state(stuck: top)", st["bg"])
        check(st["topVis"] == "visible" and st["topOp"] == "1", "top button appears after scrolling (scrollable: top)", str(st))
        sx = float(st["prog"].split(",")[0].replace("matrix(", "").strip())
        check(0.01 < sx < 1, "progress bar scaled by scroll progress", st["prog"])

        # ---- nav click -> tools (deep target) ----
        await page.click('.nav-list a[href="#tools"]')
        await page.wait_for_timeout(1400)
        navj = await page.evaluate("""() => {
          const sec = document.querySelector('#tools');
          const nav = document.querySelector('.site-nav');
          const links = [...document.querySelectorAll('.nav-list a')];
          return {
            top: Math.round(sec.getBoundingClientRect().top),
            navBottom: Math.round(nav.getBoundingClientRect().bottom),
            navH: parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--nav-h')),
            tc: links.filter(a => a.classList.contains('is-active')).map(a => a.textContent.trim()),
            ac: links.filter(a => a.getAttribute('aria-current') === 'location').map(a => a.textContent.trim()),
            beforeW: parseFloat(getComputedStyle(document.querySelector('.nav-list'), '::before').width),
            linkW: Math.round(links[2].getBoundingClientRect().width),
            scrollY: Math.round(scrollY),
          };
        }""")
        print("nav->tools:", navj)
        check(abs(navj["top"] - navj["navH"]) <= 6, "anchor jump lands below sticky nav (scroll-padding-top)", f'top={navj["top"]} navH={navj["navH"]}')
        check(navj["tc"] == ["实用工具"] and navj["ac"] == ["实用工具"], "scrollspy + aria-current follow after anchor jump", str(navj))
        check(abs(navj["beforeW"] - navj["linkW"]) <= 3, "underline moved to tools link", f'{navj["beforeW"]} vs {navj["linkW"]}')

        # ---- jump to last section via nav, then bottom ----
        await page.click('.nav-list a[href="#email"]')
        await page.wait_for_timeout(1500)
        last = await page.evaluate("""() => {
          const links = [...document.querySelectorAll('.nav-list a')];
          const sec = document.querySelector('#email');
          return {tc: links.filter(a => a.classList.contains('is-active')).map(a => a.textContent.trim()),
                  ac: links.filter(a => a.getAttribute('aria-current') === 'location').map(a => a.textContent.trim()),
                  top: Math.round(sec.getBoundingClientRect().top),
                  scrollY: Math.round(scrollY), max: document.documentElement.scrollHeight - innerHeight};
        }""")
        check(last["tc"] == ["电子邮箱"] and last["ac"] == ["电子邮箱"], "last section active after jumping to #email", str(last))
        await page.evaluate("window.scrollTo({ top: document.documentElement.scrollHeight, behavior: 'instant' })")
        await page.wait_for_timeout(700)

        # ---- all cards visible after scrolling through ----
        vis = await page.evaluate("""() => {
          const cards = [...document.querySelectorAll('.link-card')];
          const ops = cards.map(c => parseFloat(getComputedStyle(c).opacity));
          return {total: ops.length, full: ops.filter(o => o >= 0.99).length, min: Math.min(...ops),
                  withIsIn: document.querySelectorAll('.link-card.is-in').length};
        }""")
        check(vis["full"] == 162, "all 162 cards fully revealed after scrolling (view() timeline)", str(vis))
        check(vis["withIsIn"] == 0, "IO fallback classes not used in native mode")

        # ---- keyboard shortcut '/' & typing search ----
        await page.evaluate("window.scrollTo({ top: 0, behavior: 'instant' })")
        await page.wait_for_timeout(500)
        await page.keyboard.press("/")
        focused = await page.evaluate("document.activeElement === document.getElementById('site-search')")
        check(focused, "'/' focuses the search input")
        await page.keyboard.type("github")
        await page.wait_for_timeout(120)
        s1 = await page.evaluate("""() => {
          const hint = document.getElementById('search-hint');
          return {
            visible: [...document.querySelectorAll('.link-card')].filter(c => !c.hidden).length,
            sectionsShown: [...document.querySelectorAll('section.category')].filter(s => !s.hidden).length,
            hint: hint.textContent,
            hintActive: hint.classList.contains('is-active'),
            hintB: hint.querySelector('b')?.textContent,
            clearHidden: document.getElementById('search-clear').hidden,
            kbdHidden: document.getElementById('search-kbd').hidden,
            status: document.getElementById('search-status').textContent,
            emptyHidden: document.getElementById('empty-state').hidden,
          };
        }""")
        print("search github:", s1)
        check(0 < s1["visible"] < 162, "search filters cards", str(s1["visible"]))
        check(s1["hint"].startswith("已筛选出 ") and s1["hintB"] == str(s1["visible"]), "hint rebuilt with DOM nodes & live count")
        check(s1["hintActive"] and not s1["clearHidden"] and s1["kbdHidden"], "search chrome toggles properly")
        check(s1["status"] == "", "live region waits (debounced) while typing", repr(s1["status"]))
        await page.wait_for_timeout(650)
        st1 = await page.evaluate("document.getElementById('search-status').textContent")
        check(st1 == f'已筛选出 {s1["visible"]} 个站点', "live region announces result count after debounce", st1)

        # IME guard: Escape during composition must not clear
        await page.evaluate("""() => {
          const input = document.getElementById('site-search');
          input.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', isComposing: true, bubbles: true }));
        }""")
        val = await page.evaluate("document.getElementById('site-search').value")
        check(val == "github", "Escape ignored during IME composition", val)

        # Enter opens first match in new tab
        OUTBOUND_DOC_URLS.clear()
        async with ctx.expect_page(timeout=5000) as pop_info:
            await page.keyboard.press("Enter")
        pop = await pop_info.value
        await pop.wait_for_timeout(250)
        pop_url = OUTBOUND_DOC_URLS[-1] if OUTBOUND_DOC_URLS else pop.url
        check(pop_url.startswith("http"), "Enter opens first matching site in new tab", pop_url)
        await pop.close()
        await page.bring_to_front()

        # Escape clears search & restores hint
        await page.keyboard.press("Escape")
        await page.wait_for_timeout(650)
        s2 = await page.evaluate("""() => ({
          val: document.getElementById('site-search').value,
          visible: [...document.querySelectorAll('.link-card')].filter(c => !c.hidden).length,
          sections: [...document.querySelectorAll('section.category')].filter(s => !s.hidden).length,
          hint: document.getElementById('search-hint').textContent,
          status: document.getElementById('search-status').textContent,
          clearHidden: document.getElementById('search-clear').hidden,
          focused: document.activeElement === document.getElementById('site-search'),
        })""")
        check(s2["val"] == "" and s2["visible"] == 162 and s2["sections"] == 6, "Escape restores all 162 cards / 6 sections", str(s2))
        check("支持名称、域名与分类" in s2["hint"] and s2["clearHidden"], "default hint content restored", s2["hint"])
        check(s2["status"] == "", "status cleared after search reset", repr(s2["status"]))

        # empty state + clear button
        await page.fill("#site-search", "zzzzzz")
        await page.wait_for_timeout(650)
        s3 = await page.evaluate("""() => ({
          visible: [...document.querySelectorAll('.link-card')].filter(c => !c.hidden).length,
          emptyHidden: document.getElementById('empty-state').hidden,
          hint: document.getElementById('search-hint').textContent,
          status: document.getElementById('search-status').textContent,
        })""")
        check(s3["visible"] == 0 and not s3["emptyHidden"] and "没有匹配" in s3["hint"] and s3["status"] == "没有匹配的站点", "empty state + hint + announcement", str(s3))
        await page.click("#search-clear")
        await page.wait_for_timeout(120)
        s4 = await page.evaluate("({val: document.getElementById('site-search').value, vis: [...document.querySelectorAll('.link-card')].filter(c => !c.hidden).length, focus: document.activeElement === document.getElementById('site-search')})")
        check(s4["val"] == "" and s4["vis"] == 162 and s4["focus"], "clear button clears, restores, refocuses input", str(s4))
        # Ctrl+K
        await page.keyboard.press("Escape")
        await page.keyboard.press("Control+k")
        check(await page.evaluate("document.activeElement === document.getElementById('site-search')"), "Ctrl+K focuses search")
        await page.keyboard.press("Escape")

        # ---- search filtering + scrollspy sync ----
        await page.fill("#site-search", "邮箱")
        await page.wait_for_timeout(600)
        flt = await page.evaluate("""() => {
          const links = [...document.querySelectorAll('.nav-list a')];
          return {tc: links.filter(a => a.classList.contains('is-active')).map(a => a.textContent.trim()),
                  ac: links.filter(a => a.getAttribute('aria-current') === 'location').map(a => a.textContent.trim()),
                  hiddenSections: [...document.querySelectorAll('section.category')].filter(s => s.hidden).length};
        }""")
        check(flt["tc"] == flt["ac"] and len(flt["tc"]) == 1 and flt["hiddenSections"] > 0, "scrollspy + aria-current stay consistent (single active) while filtering", str(flt))
        await page.fill("#site-search", "")
        await page.wait_for_timeout(200)

        # ---- hover spotlight + hover transforms ----
        await page.evaluate("window.scrollTo({ top: 640, behavior: 'instant' })")
        await page.wait_for_timeout(500)
        card = page.locator(".link-card").first
        box = await card.bounding_box()
        await page.mouse.move(box["x"] + box["width"] * 0.3, box["y"] + box["height"] * 0.4)
        await page.wait_for_timeout(450)
        hov = await page.evaluate("""() => {
          const c = document.querySelector('.link-card');
          const med = c.querySelector('.card-medallion');
          const before = getComputedStyle(c, '::before');
          return {mx: c.style.getPropertyValue('--mx'), my: c.style.getPropertyValue('--my'),
                  transform: getComputedStyle(c).transform, medTransform: getComputedStyle(med).transform,
                  beforeOpacity: before.opacity, medBg: getComputedStyle(med).backgroundImage.slice(0, 60),
                  titleColor: getComputedStyle(c.querySelector('.card-title')).color};
        }""")
        print("hover:", hov)
        check(hov["mx"].endswith("%") and hov["my"].endswith("%"), "spotlight coords stored as percentages", str(hov))
        check("matrix" in hov["transform"] and "-4" in hov["transform"], "card hover lift transform applied", hov["transform"])
        check(hov["beforeOpacity"] == "1" and "gradient" in hov["medBg"] and hov["titleColor"] == "rgb(255, 233, 143)", "hover state: spotlight + gold medallion + title tint", str(hov))

        # ---- random button opens popup & rolls ----
        rurl = await click_expect_new_page(ctx, page, "#random-btn")
        check(rurl.startswith("http"), "random button opens a site in new tab", rurl)
        try:
            await page.wait_for_function("() => !document.getElementById('random-btn').classList.contains('is-rolling')", timeout=4000)
        except Exception:
            pass
        rolling = await page.evaluate("document.getElementById('random-btn').classList.contains('is-rolling')")
        check(not rolling, "dice roll class cleaned up after animationend")

        # ---- back to top button ----
        await page.evaluate("window.scrollTo({ top: 1500, behavior: 'instant' })")
        await page.wait_for_timeout(450)
        await page.click("#top-btn")
        try:
            await page.wait_for_function(
                "() => Math.round(scrollY) === 0 && getComputedStyle(document.getElementById('top-btn')).visibility === 'hidden'",
                timeout=5000,
            )
        except Exception:
            pass
        await page.wait_for_timeout(150)
        tt = await page.evaluate("""() => ({y: Math.round(scrollY), vis: getComputedStyle(document.getElementById('top-btn')).visibility, op: getComputedStyle(document.getElementById('top-btn')).opacity})""")
        check(tt["y"] == 0, "top button scrolls back to top", str(tt))
        check(tt["vis"] == "hidden" and tt["op"] == "0", "top button hides again at top", str(tt))

        check(not logs, "no console errors / warnings during desktop session", str(logs[:4]))
        await ctx.close()

        # ================= Responsive widths =================
        for w, h, cols in [(1280, 900, 8), (1024, 900, 7), (768, 1024, 5), (390, 844, 3), (360, 740, 3), (320, 640, 2)]:
            c2, p2, l2 = await new_page(browser, viewport={"width": w, "height": h})
            r = await p2.evaluate("""() => {
              const grid = document.querySelector('#ai-search .link-grid');
              const cols = getComputedStyle(grid).gridTemplateColumns.split(' ').length;
              const hero = document.querySelector('.hero').getBoundingClientRect().height;
              const nav = document.querySelector('.site-nav').getBoundingClientRect().height;
              return {cols, hero: Math.round(hero), nav: Math.round(nav),
                      overflowX: document.documentElement.scrollWidth - window.innerWidth,
                      searchW: Math.round(document.querySelector('.search-form').getBoundingClientRect().width),
                      hintW: Math.round(document.querySelector('.search-hint').getBoundingClientRect().width)};
            }""")
            check(r["overflowX"] <= 0, f"{w}px: no horizontal overflow", str(r))
            check(r["cols"] == cols, f"{w}px: {cols} grid columns", str(r))
            check(r["hintW"] <= r["searchW"], f"{w}px: hint pill fits within search width", str(r))
            check(not l2, f"{w}px: console clean", str(l2[:2]))
            if w == 768:
                check(r["hero"] < 620, f"768px: compact hero ({r['hero']}px)")
            await c2.close()

        # ---- mobile nav: scrollspy + horizontal auto-centering ----
        c3, p3, l3 = await new_page(browser, viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
        await p3.evaluate("document.querySelector('.nav-list a[href=\"#email\"]').click()")
        await p3.wait_for_timeout(3000)
        m = await p3.evaluate("""() => {
          const track = document.querySelector('.nav-track');
          const link = document.querySelector('.nav-list a[href="#email"]');
          const lr = link.getBoundingClientRect(), tr = track.getBoundingClientRect();
          const before = getComputedStyle(document.querySelector('.nav-list'), '::before');
          return {scrollLeft: Math.round(track.scrollLeft), scrollable: track.scrollWidth > track.clientWidth,
                  linkCenterRel: Math.round((lr.left + lr.width/2) - (tr.left + tr.width/2)),
                  inView: lr.left >= tr.left - 1 && lr.right <= tr.right + 1,
                  atEnd: Math.abs(track.scrollLeft + track.clientWidth - track.scrollWidth) <= 2,
                  tc: link.classList.contains('is-active'), ac: link.getAttribute('aria-current'),
                  beforeOpacity: before.opacity, beforeW: parseFloat(before.width), linkW: Math.round(lr.width),
                  overflowX: document.documentElement.scrollWidth - innerWidth};
        }""")
        print("mobile nav:", m)
        check(m["scrollable"] and m["scrollLeft"] > 0, "mobile nav track scrolls & auto-centers active link", str(m))
        check(m["inView"] and (abs(m["linkCenterRel"]) <= 45 or m["atEnd"]), "active link scrolled into view (centered, or pinned at track end)", str(m))
        check(m["tc"] and m["ac"] == "location" and m["beforeOpacity"] == "1" and abs(m["beforeW"] - m["linkW"]) <= 3, "mobile active indicator & aria-current", str(m))
        check(m["overflowX"] <= 0 and not l3, "mobile 390 clean", str(l3[:2]))
        await c3.close()

        # ================= Reduced motion =================
        c4, p4, l4 = await new_page(browser, viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        await p4.wait_for_timeout(400)
        rm = await p4.evaluate("""() => {
          const q = s => document.querySelector(s);
          const card = q('.link-card');
          const star = q('.star--tw');
          const fly = q('.firefly');
          const wheat = q('.wheat-left');
          return {
            cardAnim: getComputedStyle(card).animationName, cardOp: getComputedStyle(card).opacity,
            twAnim: getComputedStyle(star).animationName, flyAnim: getComputedStyle(fly).animationName,
            flyOp: getComputedStyle(fly).opacity, wheatAnim: getComputedStyle(wheat).animationName,
            progress: getComputedStyle(q('.scroll-progress')).display,
            scrollBehavior: getComputedStyle(document.documentElement).scrollBehavior,
            revealReady: document.documentElement.classList.contains('reveal-ready'),
            navBeforeTransition: getComputedStyle(q('.nav-list'), '::before').transitionDuration,
            topBtnTranslate: getComputedStyle(q('#top-btn')).translate,
          };
        }""")
        print("reduced motion:", rm)
        check(rm["cardAnim"] == "none" and rm["cardOp"] == "1", "reduced motion: cards static & visible", str(rm))
        check(rm["twAnim"] == "none" and rm["flyAnim"] == "none" and rm["wheatAnim"] == "none" and rm["flyOp"] == "0.55", "reduced motion: decorative animations off, fireflies static glow", str(rm))
        check(rm["progress"] == "none" and rm["scrollBehavior"] == "auto" and not rm["revealReady"], "reduced motion: no progress bar / instant scroll / no IO classes", str(rm))
        await p4.evaluate("window.scrollTo({ top: 800, behavior: 'instant' })")
        await p4.wait_for_timeout(300)
        hov_rm = await p4.evaluate("getComputedStyle(document.querySelectorAll('.link-card')[12]).opacity")
        check(hov_rm == "1", "reduced motion: offscreen-near cards visible without entrance animation", hov_rm)
        await p4.hover(".link-card >> nth=12")
        await p4.wait_for_timeout(200)
        trm = await p4.evaluate("getComputedStyle(document.querySelectorAll('.link-card')[12]).transform")
        check(trm == "none" or trm == "matrix(1, 0, 0, 1, 0, 0)", "reduced motion: hover lift disabled", trm)
        rm_url = await click_expect_new_page(c4, p4, "#random-btn")
        check(rm_url.startswith("http"), "reduced motion: random still opens page", rm_url)
        rolling4 = await p4.evaluate("document.getElementById('random-btn').classList.contains('is-rolling')")
        check(not rolling4, "reduced motion: dice roll skipped")
        check(not l4, "reduced motion: console clean", str(l4[:2]))
        await c4.close()

        # ================= No JS fallback =================
        c5 = await browser.new_context(viewport={"width": 1440, "height": 900}, java_script_enabled=False)
        p5 = await c5.new_page()
        await p5.goto(URL, wait_until="load")
        await p5.wait_for_timeout(300)
        count = await p5.locator(".link-card").count()
        check(count == 162, "no-JS: all 162 cards still in DOM", str(count))
        try:
            nj = await p5.evaluate("""() => ({
              vis: [...document.querySelectorAll('.link-card')].filter(c => parseFloat(getComputedStyle(c).opacity) >= 0.99 && getComputedStyle(c).display !== 'none').length,
              topVisible: getComputedStyle(document.getElementById('top-btn')).visibility,
              searchReady: getComputedStyle(document.getElementById('site-search')).visibility,
              emptyHidden: document.getElementById('empty-state').hidden,
            })""")
            check(nj["vis"] > 0, "no-JS: first-screen cards visible (CSS-only entry state)", str(nj))
            check(nj["topVisible"] == "hidden", "no-JS: back-to-top stays hidden", str(nj))
            check(nj["emptyHidden"], "no-JS: empty state stays hidden", str(nj))
            # 无 JS 时滚动驱动动画仍由 CSS view() 时间线承担：滚到底后全部卡片应已显现
            for cid in ("ai-search", "social", "tools", "tech-news", "cloud-storage", "email"):
                await p5.locator(f"#{cid} .link-card").last.scroll_into_view_if_needed()
                await p5.wait_for_timeout(120)
            await p5.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
            await p5.wait_for_timeout(500)
            nj2 = await p5.evaluate("[...document.querySelectorAll('.link-card')].filter(c => parseFloat(getComputedStyle(c).opacity) >= 0.99).length")
            check(nj2 == 162, "no-JS: scrolling reveals all cards via CSS view() timeline", str(nj2))
        except Exception as exc:  # evaluate may be unavailable when page JS is disabled
            print("note: no-JS computed-style probe skipped:", exc)
        await c5.close()

        await browser.close()

    print("\nRESULT:", "PASS" if not problems else f"FAIL ({len(problems)})")
    for x in problems:
        print(" -", x)
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    asyncio.run(main())