/* 玄帷 · 企业级前端增强：主题 / 语言 / PWA安装 / Toast / 快捷键 / 滚动进度 */
(function () {
  'use strict';

  /* ---------- Toast 通知系统 ---------- */
  window.XVToast = function (msg, type) {
    var box = document.getElementById('toastBox');
    if (!box) {
      box = document.createElement('div');
      box.id = 'toastBox';
      box.className = 'toast-box';
      document.body.appendChild(box);
    }
    var t = document.createElement('div');
    t.className = 'toast ' + (type || 'info');
    t.textContent = msg;
    box.appendChild(t);
    requestAnimationFrame(function () { t.classList.add('show'); });
    setTimeout(function () {
      t.classList.remove('show');
      setTimeout(function () { t.remove(); }, 300);
    }, 2600);
  };

  /* ---------- 主题系统 ---------- */
  var THEMES = {
    abyss:     { primary: '#b8272d', bg: '#070708', accent: '#e5343d' },
    bloodmoon: { primary: '#ff3b3b', bg: '#0c0607', accent: '#ff6b5b' },
    archive:   { primary: '#8b1a1f', bg: '#e8e4db', accent: '#b8272d' },
    jade:      { primary: '#2e8b7a', bg: '#060b0a', accent: '#4fd1b5' },
    void:      { primary: '#8b5cf6', bg: '#08060d', accent: '#a78bfa' }
  };
  function applyTheme(name) {
    var t = THEMES[name] || THEMES.abyss;
    var r = document.documentElement;
    r.setAttribute('data-theme', name);
    r.style.setProperty('--blood', t.primary);
    r.style.setProperty('--blood-bright', t.accent);
    try { localStorage.setItem('xv_theme', name); } catch (e) {}
    document.querySelectorAll('[data-theme-opt]').forEach(function (el) {
      el.classList.toggle('active', el.getAttribute('data-theme-opt') === name);
    });
    if (name === 'archive') document.body.classList.add('theme-light');
    else document.body.classList.remove('theme-light');
  }
  window.XVTheme = applyTheme;
  try { applyTheme(localStorage.getItem('xv_theme') || 'abyss'); } catch (e) { applyTheme('abyss'); }

  /* ---------- 语言切换（全站 UI 关键词） ---------- */
  var I18N = {
    '序': 'HOME', '档案': 'ARCHIVE', '图鉴': 'CODEX', '宇宙': 'REALMS', '圣经': 'LORE',
    '图谱': 'GRAPH', '编年': 'TIMELINE', '✦ 锻造炉': '✦ FORGE', '◈ 编纂官': '◈ ORACLE',
    '社群': 'COMMUNITY', '+ 提交': '+ SUBMIT', '⌕ 全站搜索': '⌕ SEARCH',
    '# 标签云': '# TAGS', '◷ 每日档案': '◷ DAILY FILE', '⚄ 随机探索': '⚄ EXPLORE',
    '▲ 排行榜': '▲ RANKS', '✦ 徽章': '✦ BADGES', '登录': 'LOGIN',
    '+ 加入帷幕': '+ JOIN THE VEIL', '登出': 'LOGOUT'
  };
  var REV = {}; Object.keys(I18N).forEach(function (k) { REV[I18N[k]] = k; });
  function setLang(lang) {
    try { localStorage.setItem('xv_lang', lang); } catch (e) {}
    document.documentElement.setAttribute('lang', lang === 'en' ? 'en' : 'zh-CN');
    document.querySelectorAll('[data-i18n]').forEach(function (el) {
      var key = el.getAttribute('data-i18n');
      if (!I18N[key]) return;
      el.textContent = (lang === 'en') ? I18N[key] : key;
    });
    var lbl = document.getElementById('langLabel');
    if (lbl) lbl.textContent = lang === 'en' ? 'EN/中' : '中/EN';
    window.XVToast(lang === 'en' ? 'Language: English (partial)' : '语言：中文');
  }
  window.XVLang = setLang;
  try {
    var savedLang = localStorage.getItem('xv_lang');
    if (savedLang === 'en') setLang('en');
  } catch (e) {}

  /* ---------- PWA 安装（唯一实现，注册到 window.__xvInstallPrompt） ---------- */
  function setPrompt(e) {
    if (e) { e.preventDefault(); window.__xvInstallPrompt = e; }
    var btn = document.getElementById('installBtn');
    if (btn) { btn.style.display = 'inline-flex'; btn.classList.add('install-ready'); }
  }
  // head 内联脚本已最早捕获；此处再补一次监听以覆盖后续触发，统一写入同一变量
  window.addEventListener('beforeinstallprompt', setPrompt);
  window.XVInstall = function () {
    var p = window.__xvInstallPrompt || window.__xvDeferredPrompt;
    if (p && typeof p.prompt === 'function') {
      try { window.XVTrack && XVTrack.event('install_click', 'pwa'); } catch (e) {}
      p.prompt();
      return p.userChoice.then(function (r) {
        if (r.outcome === 'accepted') {
          window.XVToast('✓ 玄帷已安装 / Installed', 'success');
          try { window.XVTrack && XVTrack.install('pwa'); } catch (e) {}
        }
        window.__xvInstallPrompt = null; window.__xvDeferredPrompt = null;
      }).catch(function () { window.location.href = '/install'; });
    }
    // 无原生事件：弹出平台化指引（iOS 用 Safari「分享→添加到主屏幕」）
    showInstallGuide();
  };
  function showInstallGuide() {
    if (document.getElementById('xvInstallGuide')) { document.getElementById('xvInstallGuide').remove(); }
    var ua = navigator.userAgent || '';
    var ios = /iPad|iPhone|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
    var wx = /MicroMessenger/i.test(ua);
    var steps = wx
      ? '你正在微信内：请先点右上角「···」→「在浏览器打开」，再按下方步骤操作。'
      : (ios
        ? '① 点击 Safari 底部中间的「分享」图标 ⬆️　② 下滑选择「添加到主屏幕」　③ 点右上角「添加」'
        : '① 点击浏览器右上角「⋮」菜单　② 选择「安装应用」或「添加到主屏幕」　③ 确认安装');
    try { window.XVTrack && XVTrack.event('install_click', 'guide'); } catch (e) {}
    var box = document.createElement('div');
    box.id = 'xvInstallGuide';
    box.style.cssText = 'position:fixed;inset:0;z-index:100060;background:rgba(0,0,0,.86);display:flex;align-items:center;justify-content:center;padding:20px';
    box.innerHTML = '<div style="max-width:440px;width:100%;background:#111318;border:1px solid #b8272d;padding:26px;color:#e8e4db;line-height:1.9">' +
      '<div style="font-family:var(--serif);font-size:22px;margin-bottom:6px">安装玄帷到主屏幕</div>' +
      '<div style="font-size:13px;color:#9a9aa2;margin-bottom:16px">像 App 一样全屏使用，支持离线浏览，永久免费。</div>' +
      '<div style="font-size:14px">' + steps + '</div>' +
      '<div style="margin-top:18px;display:flex;gap:10px;flex-wrap:wrap"><a href="/install" style="flex:1;text-align:center;background:#b8272d;color:#fff;padding:11px;text-decoration:none;font-weight:700">查看图文教程</a><button id="xvGuideClose" style="flex:1;background:transparent;color:#e8e4db;border:1px solid #444;padding:11px;cursor:pointer">知道了</button></div>' +
      '</div>';
    document.body.appendChild(box);
    document.getElementById('xvGuideClose').onclick = function () { box.remove(); };
    box.onclick = function (e) { if (e.target === box) box.remove(); };
  }

  /* ---------- Service Worker 注册 + 温和更新提示 ---------- */
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', function () {
      navigator.serviceWorker.register('/sw.js').then(function (reg) {
        function notifyUpdate() {
          // 不强制刷新（避免打断用户填表/AI生成），仅显示低调提示条，由用户决定何时更新
          if (document.getElementById('xvUpdateBar')) return;
          try { if (sessionStorage.getItem('xvUpdateDismissed') === '1') return; } catch (e) {}
          var bar = document.createElement('div');
          bar.id = 'xvUpdateBar';
          bar.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:99998;background:#b8272d;color:#fff;font:13px/1.5 system-ui,sans-serif;display:flex;align-items:center;justify-content:center;gap:14px;padding:10px 16px;box-shadow:0 -4px 20px rgba(0,0,0,.4)';
          bar.innerHTML = '<span>⟳ 玄帷已更新到最新版本</span><button id="xvUpdateNow" style="background:#fff;color:#b8272d;border:0;border-radius:4px;padding:5px 14px;font-weight:700;cursor:pointer">立即刷新</button><button id="xvUpdateClose" style="background:transparent;color:#fff;border:0;cursor:pointer;font-size:18px;line-height:1">×</button>';
          document.body.appendChild(bar);
          document.getElementById('xvUpdateNow').addEventListener('click', function () { location.reload(); });
          document.getElementById('xvUpdateClose').addEventListener('click', function () {
            bar.remove(); try { sessionStorage.setItem('xvUpdateDismissed', '1'); } catch (e) {}
          });
        }
        // 新 SW 立即激活（不 reload、不打断用户），同时显示低调提示条告知更新
        if (reg.waiting) { reg.waiting.postMessage({ type: 'SKIP_WAITING' }); notifyUpdate(); }
        reg.addEventListener('updatefound', function () {
          var nw = reg.installing;
          if (!nw) return;
          nw.addEventListener('statechange', function () {
            if (nw.state === 'installed' && navigator.serviceWorker.controller) {
              nw.postMessage({ type: 'SKIP_WAITING' }); // 激活新 SW，但不强制刷新页面
              notifyUpdate();
            }
          });
        });
      }).catch(function () {});
    });
  }

  /* ---------- 滚动进度条 ---------- */
  function progress() {
    var bar = document.getElementById('readProgress');
    if (!bar) return;
    var h = document.documentElement;
    var p = (h.scrollTop / (h.scrollHeight - h.clientHeight)) * 100;
    bar.style.width = (isNaN(p) ? 0 : p) + '%';
  }
  window.addEventListener('scroll', progress, { passive: true });
  progress();

  /* ---------- 键盘快捷键 ---------- */
  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) {
      e.preventDefault();
      var s = document.querySelector('input[name="q"], #searchInput');
      if (s) s.focus();
    }
    if (e.key === 'Escape') {
      var p = document.getElementById('themePanel');
      if (p) p.classList.remove('open');
    }
  });

  /* ---------- 面板开关（自适应视口，杜绝被 body overflow-x:hidden 裁切） ---------- */
  function clampPanel(p) {
    if (!p) return;
    p.style.maxWidth = '';
    var pad = 10; // 视口左右安全边距
    var btn = p.previousElementSibling; // 触发按钮
    var br = btn ? btn.getBoundingClientRect() : {left: pad, bottom: 60, right: 100};
    var pw = p.offsetWidth || 200;
    // 期望：面板左缘对齐按钮左缘；向右展开。若右侧放不下，则改为右缘对齐视口右缘。
    var left = br.left;
    if (left + pw > window.innerWidth - pad) left = window.innerWidth - pad - pw;
    if (left < pad) left = pad;
    // fixed 定位：脱离 sticky/flex 布局，彻底避免祖先与 overflow-x:hidden 的裁切。
    p.style.position = 'fixed';
    p.style.top = (br.bottom + 6) + 'px';
    p.style.left = left + 'px';
    p.style.right = 'auto';
    p.style.maxWidth = Math.max(pw, window.innerWidth - pad * 2) + 'px';
  }
  function resetPanel(p) {
    if (!p) return;
    p.style.position = '';
    p.style.top = '';
    p.style.left = '';
    p.style.right = '';
    p.style.maxWidth = '';
  }
  window.XVTogglePanel = function (id) {
    var p = document.getElementById(id);
    if (!p) return;
    var willOpen = !p.classList.contains('open');
    p.classList.toggle('open', willOpen);
    if (willOpen) clampPanel(p); else resetPanel(p);
  };
  // 视口变化/滚动时：开着就重新钳制，滚动则关闭（避免 fixed 面板脱离按钮飘走）。
  window.addEventListener('resize', function () {
    var p = document.getElementById('themePanel');
    if (p && p.classList.contains('open')) clampPanel(p);
  });
  window.addEventListener('scroll', function () {
    var p = document.getElementById('themePanel');
    if (p && p.classList.contains('open')) { p.classList.remove('open'); resetPanel(p); }
  }, {passive: true});
  // 点击面板外部关闭（含主题面板），提升体验。
  document.addEventListener('click', function (e) {
    var p = document.getElementById('themePanel');
    if (!p || !p.classList.contains('open')) return;
    var btn = p.previousElementSibling;
    if (p.contains(e.target) || (btn && btn.contains(e.target))) return;
    p.classList.remove('open'); resetPanel(p);
  });
})();
