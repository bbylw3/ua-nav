(() => {
  const root = document.documentElement;
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const canHover = window.matchMedia('(hover: hover) and (pointer: fine)');
  const supports = (query) =>
    typeof CSS !== 'undefined' && typeof CSS.supports === 'function' && CSS.supports(query);

  /* 平台能力检测：现代路径优先，脚本仅为不支持的原生特性兜底 */
  const supportsScrollState = supports('container-type: scroll-state');
  const supportsScrollTimeline = supports('animation-timeline: scroll()');
  const supportsViewTimeline = supports('(animation-timeline: view()) and (animation-range: entry)');

  /* ==========================================================
     1. 导航：高度同步 / 滚动高亮（scrollspy）
     · 以 rAF 节流读取可视分类位置，切换 .is-active 与 aria-current
     · 视觉下划线由 CSS 锚点定位到 a.is-active，不依赖逐帧写样式
     ========================================================== */
  const nav = document.querySelector('.site-nav');
  const navTrack = nav?.querySelector('.nav-track');
  const navLinks = nav ? [...nav.querySelectorAll('.nav-list a[href^="#"]')] : [];
  const sections = [...document.querySelectorAll('main > section.category')];

  const getNavTop = () => (nav ? parseFloat(getComputedStyle(nav).top) || 0 : 0);

  const syncNavHeight = () => {
    if (!nav) return;
    const height = nav.getBoundingClientRect().height + getNavTop() + 22;
    root.style.setProperty('--nav-h', `${Math.ceil(height)}px`);
  };

  const scrollActiveIntoView = (active) => {
    if (!navTrack || !active || navTrack.scrollWidth <= navTrack.clientWidth + 1) return;
    const target = active.offsetLeft + active.offsetWidth / 2 - navTrack.clientWidth / 2;
    navTrack.scrollTo({ left: Math.max(0, target), behavior: reduceMotion.matches ? 'auto' : 'smooth' });
  };

  let activeId = '';
  const setActive = (id) => {
    if (!id || id === activeId) return;
    activeId = id;
    let activeLink = null;
    for (const link of navLinks) {
      const isActive = link.hash === `#${id}`;
      link.classList.toggle('is-active', isActive);
      if (isActive) {
        link.setAttribute('aria-current', 'location');
        activeLink = link;
      } else {
        link.removeAttribute('aria-current');
      }
    }
    scrollActiveIntoView(activeLink);
  };

  const clearActive = () => {
    if (activeId === '') return;
    activeId = '';
    for (const link of navLinks) {
      link.classList.remove('is-active');
      link.removeAttribute('aria-current');
    }
  };

  const updateSpy = () => {
    if (!nav) return;
    const visible = sections.filter((section) => !section.hidden);
    if (!visible.length) {
      clearActive();
      return;
    }
    const navBottom = nav.getBoundingClientRect().bottom;
    let current = visible[0];
    for (const section of visible) {
      if (section.getBoundingClientRect().top <= navBottom + 44) current = section;
      else break;
    }
    if (window.scrollY + window.innerHeight >= root.scrollHeight - 4) {
      current = visible[visible.length - 1];
    }
    setActive(current.id);
  };

  /* 顶部进度条：不支持滚动驱动动画时用脚本兜底（同样遵守降低动效偏好） */
  const progressBar = document.querySelector('.scroll-progress');
  const updateProgressFallback = () => {
    if (!progressBar || supportsScrollTimeline || reduceMotion.matches) return;
    const max = root.scrollHeight - window.innerHeight;
    const ratio = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
    progressBar.style.transform = `scaleX(${ratio})`;
  };

  const updateChrome = () => {
    if (!nav) return;
    if (!supportsScrollState) {
      nav.classList.toggle('is-stuck', nav.getBoundingClientRect().top <= getNavTop() + 0.5);
    }
    updateProgressFallback();
    updateSpy();
  };

  let scrollTick = false;
  const onScroll = () => {
    if (scrollTick) return;
    scrollTick = true;
    requestAnimationFrame(() => {
      scrollTick = false;
      updateChrome();
    });
  };

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener(
    'resize',
    () => {
      syncNavHeight();
      updateSpy();
    },
    { passive: true }
  );

  if (nav && 'ResizeObserver' in window) {
    new ResizeObserver(syncNavHeight).observe(nav);
  }

  syncNavHeight();
  updateChrome();

  /* ==========================================================
     2. 实时搜索过滤
     ========================================================== */
  const searchForm = document.getElementById('search-form');
  const searchInput = document.getElementById('site-search');
  const searchClear = document.getElementById('search-clear');
  const searchKbd = document.getElementById('search-kbd');
  const searchHint = document.getElementById('search-hint');
  const searchStatus = document.getElementById('search-status');
  const emptyState = document.getElementById('empty-state');

  // 默认提示的 DOM 节点快照（用 DOM API 重建提示节点，避免拼接 HTML 字符串）
  const defaultHintNodes = searchHint ? [...searchHint.childNodes].map((node) => node.cloneNode(true)) : [];

  const makeKbd = (label) => {
    const kbd = document.createElement('kbd');
    kbd.textContent = label;
    return kbd;
  };
  const makeCount = (value) => {
    const b = document.createElement('b');
    b.textContent = value;
    return b;
  };
  const setHint = (nodes) => {
    if (searchHint) searchHint.replaceChildren(...nodes);
  };

  // 读屏播报去抖：频繁输入时不刷屏
  let statusTimer = 0;
  const announce = (message) => {
    if (!searchStatus) return;
    window.clearTimeout(statusTimer);
    statusTimer = window.setTimeout(() => {
      searchStatus.textContent = message;
    }, 500);
  };

  const cards = [...document.querySelectorAll('.link-card')].map((li) => {
    const a = li.querySelector('a');
    const section = li.closest('section.category');
    const title = li.querySelector('.card-title')?.textContent.trim() || '';
    let host = '';
    try {
      host = new URL(a?.href || '').hostname.replace(/^www\./, '');
    } catch (_) {}
    const category = section?.querySelector('.category-title')?.textContent.trim() || '';
    return {
      li,
      a,
      haystack: `${title} ${host} ${category}`.toLowerCase(),
      section,
    };
  });

  const applyFilter = () => {
    const raw = searchInput ? searchInput.value : '';
    const tokens = raw.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const searching = tokens.length > 0;

    if (searching) root.classList.add('filter-touched');
    document.body.classList.toggle('is-searching', searching);
    if (searchClear) searchClear.hidden = !searching;
    if (searchKbd) searchKbd.hidden = searching;

    let shownTotal = 0;
    const perSection = new Map();

    for (const card of cards) {
      const match = !searching || tokens.every((token) => card.haystack.includes(token));
      card.li.hidden = !match;
      if (match) {
        shownTotal += 1;
        perSection.set(card.section, (perSection.get(card.section) || 0) + 1);
        // 仅在不支持 view() 时间线的兜底模式下需要手动标记入场
        if (!supportsViewTimeline && (searching || root.classList.contains('filter-touched'))) {
          card.li.classList.add('is-in');
        }
      }
    }

    for (const section of sections) {
      const shown = perSection.get(section) || 0;
      section.hidden = searching && shown === 0;
    }

    if (emptyState) emptyState.hidden = !(searching && shownTotal === 0);

    if (searchHint) {
      if (searching) {
        searchHint.classList.add('is-active');
        if (shownTotal > 0) {
          setHint([
            '已筛选出 ',
            makeCount(String(shownTotal)),
            ' 个站点 · ',
            makeKbd('Enter'),
            ' 打开首个 · ',
            makeKbd('Esc'),
            ' 清空',
          ]);
        } else {
          setHint(['没有匹配的站点 · ', makeKbd('Esc'), ' 清空搜索']);
        }
      } else {
        searchHint.classList.remove('is-active');
        setHint(defaultHintNodes.map((node) => node.cloneNode(true)));
      }
    }

    announce(searching ? (shownTotal > 0 ? `已筛选出 ${shownTotal} 个站点` : '没有匹配的站点') : '');

    updateChrome();
  };

  const openFirstMatch = () => {
    const first = cards.find((card) => !card.li.hidden);
    if (first?.a) first.a.click();
  };

  searchInput?.addEventListener('input', applyFilter);
  searchForm?.addEventListener('submit', (event) => {
    event.preventDefault();
    openFirstMatch();
  });
  searchClear?.addEventListener('click', () => {
    if (searchInput) {
      searchInput.value = '';
      searchInput.focus();
    }
    applyFilter();
  });

  document.addEventListener('keydown', (event) => {
    // 输入法组合期间不拦截按键（例如用 Esc 取消候选词）
    if (event.isComposing || event.keyCode === 229) return;

    const target = event.target;
    const typing =
      target instanceof HTMLElement &&
      (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA' || target.isContentEditable);

    if (event.key === 'Escape' && searchInput) {
      if (searchInput.value) {
        searchInput.value = '';
        applyFilter();
      }
      if (document.activeElement === searchInput) searchInput.blur();
      return;
    }

    if (
      !typing &&
      !event.altKey &&
      (event.key === '/' || ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k'))
    ) {
      event.preventDefault();
      searchInput?.focus();
      searchInput?.select();
    }
  });

  // 恢复浏览器自动填充 / 往返缓存可能留下的搜索词
  applyFilter();

  /* ==========================================================
     3. 卡片跟随指针的聚光（仅精确指针设备；坐标用百分比传入 CSS）
     ========================================================== */
  const main = document.querySelector('main');
  if (main && canHover.matches) {
    let pendingEvent = null;
    let pointerTick = false;
    main.addEventListener(
      'pointermove',
      (event) => {
        pendingEvent = event;
        if (pointerTick) return;
        pointerTick = true;
        requestAnimationFrame(() => {
          pointerTick = false;
          const ev = pendingEvent;
          pendingEvent = null;
          const card = ev.target instanceof Element ? ev.target.closest('.link-card') : null;
          if (!card) return;
          const rect = card.getBoundingClientRect();
          if (!rect.width || !rect.height) return;
          card.style.setProperty('--mx', `${(((ev.clientX - rect.left) / rect.width) * 100).toFixed(1)}%`);
          card.style.setProperty('--my', `${(((ev.clientY - rect.top) / rect.height) * 100).toFixed(1)}%`);
        });
      },
      { passive: true }
    );
  }

  /* ==========================================================
     4. 卡片滚动入场兜底：CSS view() 时间线不可用时才启用 IntersectionObserver
     ========================================================== */
  if (!supportsViewTimeline && !reduceMotion.matches && 'IntersectionObserver' in window) {
    root.classList.add('reveal-ready');
    const observer = new IntersectionObserver(
      (entries) => {
        let order = 0;
        for (const entry of entries) {
          if (!entry.isIntersecting) continue;
          const card = entry.target;
          card.style.setProperty('--stagger', String(Math.min(order, 7)));
          order += 1;
          card.classList.add('is-in');
          observer.unobserve(card);
        }
      },
      { rootMargin: '0px 0px -4% 0px', threshold: 0.01 }
    );
    for (const card of cards) observer.observe(card.li);
  }

  /* ==========================================================
     5. 随机探索 & 回到顶部
     ========================================================== */
  const randomBtn = document.getElementById('random-btn');
  randomBtn?.addEventListener('click', () => {
    const pool = cards.filter((card) => !card.li.hidden);
    if (!pool.length) return;
    const pick = pool[Math.floor(Math.random() * pool.length)];
    pick.a?.click();
    if (!reduceMotion.matches) {
      randomBtn.classList.remove('is-rolling');
      void randomBtn.offsetWidth;
      randomBtn.classList.add('is-rolling');
    }
  });
  randomBtn?.addEventListener('animationend', () => randomBtn.classList.remove('is-rolling'));

  const topBtn = document.getElementById('top-btn');
  topBtn?.addEventListener('click', () => {
    window.scrollTo({ top: 0, behavior: reduceMotion.matches ? 'auto' : 'smooth' });
  });
})();
