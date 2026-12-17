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

  /* ---------- PWA 安装 ---------- */
  var deferredPrompt = null;
  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault();
    deferredPrompt = e;
    var btn = document.getElementById('installBtn');
    if (btn) btn.style.display = 'inline-flex';
  });
  window.XVInstall = function () {
    if (!deferredPrompt) {
      window.XVToast('请用浏览器菜单「添加到主屏幕」安装 / Use browser menu to install');
      return;
    }
    deferredPrompt.prompt();
    deferredPrompt.userChoice.then(function (r) {
      if (r.outcome === 'accepted') window.XVToast('玄帷已安装 / Installed');
      deferredPrompt = null;
    });
  };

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

  /* ---------- 面板开关 ---------- */
  window.XVTogglePanel = function (id) {
    var p = document.getElementById(id);
    if (p) p.classList.toggle('open');
  };
})();
