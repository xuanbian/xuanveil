/* 玄帷 · 全站行为观测引擎（署名玄编）
 * 记录一切用户/访客操作 → Supabase events/visitors（经同源 /api/sb 代理）
 * 静默、节流、零阻塞。任何失败都不影响页面功能。
 */
(function () {
  'use strict';
  if (window.__XV_TRACK_LOADED) return;
  window.__XV_TRACK_LOADED = true;

  var KEY = 'xv_vid';
  var SITE = 'xuanveil';
  function vid() {
    try {
      var v = localStorage.getItem(KEY);
      if (!v) { v = 'v_' + Date.now().toString(36) + '_' + Math.random().toString(36).slice(2, 9); localStorage.setItem(KEY, v); }
      return v;
    } catch (e) { return 'v_anon_' + Math.random().toString(36).slice(2); }
  }
  function user() {
    try {
      var s = localStorage.getItem('xuanveil:user');
      if (!s) return { handle: '', display: '' };
      var u = JSON.parse(s);
      return { handle: u.handle || u.username || '', display: u.display || u.display_name || '' };
    } catch (e) { return { handle: '', display: '' }; }
  }
  function ua() { try { return (navigator.userAgent || '').slice(0, 240); } catch (e) { return ''; } }
  function screen() { try { return (screen.width || 0) + 'x' + (screen.height || 0) + '@' + (window.devicePixelRatio || 1); } catch (e) { return ''; } }
  function ref() { try { return document.referrer.slice(0, 240); } catch (e) { return ''; } }

  var pending = [], flushing = false, timer = null;
  function flush() {
    if (flushing || !pending.length) return;
    var cloud = window.XVCloud;
    if (!cloud || !cloud.rpc) { schedule(); return; }
    flushing = true;
    var batch = pending.slice(); pending = [];
    // 逐条写入（RPC 单事件），并发合并；失败丢弃，绝不重试风暴
    Promise.all(batch.map(function (e) {
      return cloud.rpc('xv_track', {
        p_vid: e.vid, p_kind: e.kind, p_label: e.label || '', p_path: e.path || '',
        p_detail: e.detail || '', p_handle: e.handle || '', p_display: e.display || '',
        p_ua: e.ua || '', p_screen: e.screen || '', p_referrer: e.ref || ''
      }).catch(function () { return null; });
    })).then(function () { flushing = false; if (pending.length) schedule(); }, function () { flushing = false; });
  }
  function schedule() { if (timer) return; timer = setTimeout(function () { timer = null; flush(); }, 900); }

  function emit(kind, label, detail, path) {
    try {
      var u = user();
      pending.push({
        vid: vid(), kind: kind, label: String(label || '').slice(0, 120),
        path: String(path || location.pathname).slice(0, 200),
        detail: typeof detail === 'string' ? detail.slice(0, 500) : JSON.stringify(detail || {}).slice(0, 500),
        handle: u.handle, display: u.display, ua: ua(), screen: screen(), ref: ref()
      });
      if (pending.length >= 1) schedule();
    } catch (e) {}
  }

  // ---- 页面浏览 ----
  emit('pageview', document.title.split('|')[0].trim(), '{}');

  // ---- 停留时长（visibilitychange + beforeunload）----
  var enter = Date.now();
  function dwell() {
    var s = Math.round((Date.now() - enter) / 1000);
    if (s >= 2) emit('dwell', document.title.split('|')[0].trim(), JSON.stringify({ seconds: s }));
  }
  document.addEventListener('visibilitychange', function () { if (document.hidden) dwell(); });
  window.addEventListener('pagehide', dwell);

  // ---- 点击热力（委托，节流同类）----
  var clickAt = {}, CLICK_CAP = 400;
  document.addEventListener('click', function (e) {
    try {
      var el = e.target.closest('a,button,[onclick],[data-g],[data-nav]');
      if (!el) return;
      var label = (el.getAttribute('title') || el.textContent || el.getAttribute('href') || el.id || el.className || 'tap').toString().replace(/\s+/g, ' ').trim().slice(0, 80);
      var href = el.getAttribute('href') || '';
      var now = Date.now();
      if (clickAt[label] && now - clickAt[label] < 1500) return;
      clickAt[label] = now;
      emit('click', label, JSON.stringify({ href: href, tag: el.tagName }), location.pathname);
    } catch (err) {}
  }, true);

  // ---- 滚动深度（25/50/75/100 各一次）----
  var depths = {};
  function onScroll() {
    try {
      var h = document.documentElement.scrollHeight - window.innerHeight;
      if (h <= 0) return;
      var pct = Math.min(100, Math.round(window.scrollY / h * 100));
      [25, 50, 75, 100].forEach(function (d) {
        if (pct >= d && !depths[d]) { depths[d] = 1; emit('scroll', 'scroll_' + d, JSON.stringify({ pct: pct })); }
      });
    } catch (e) {}
  }
  var sTimer;
  window.addEventListener('scroll', function () { if (sTimer) return; sTimer = setTimeout(function () { sTimer = null; onScroll(); }, 250); }, { passive: true });

  // ---- 错误捕获 ----
  window.addEventListener('error', function (e) {
    emit('error', (e.message || 'js_error').slice(0, 100), JSON.stringify({ src: (e.filename || '').split('/').pop(), line: e.lineno }));
  }, true);
  window.addEventListener('unhandledrejection', function (e) {
    emit('error', 'promise_reject', JSON.stringify({ reason: String((e.reason && e.reason.message) || e.reason || '').slice(0, 120) }));
  });

  // ---- 关键业务事件：监听 localStorage 变化识别注册/登录/投稿等 ----
  var lastUser = null;
  try { lastUser = localStorage.getItem('xuanveil:user'); } catch (e) {}
  window.addEventListener('storage', function (e) {
    if (e.key === 'xuanveil:user' && e.newValue && e.newValue !== lastUser) {
      lastUser = e.newValue;
      var isNew = /"ok"\s*:\s*true/.test(e.newValue) && !/login/.test(location.pathname);
      emit(isNew ? 'register' : 'login', user().handle || 'auth', '{}');
    }
  });
  // 同页面内写入也捕获（包装 Storage.prototype.setItem）
  try {
    var origSet = Storage.prototype.setItem;
    Storage.prototype.setItem = function (k, v) {
      if (k === 'xuanveil:user' && v && v !== lastUser) {
        lastUser = v;
        var reg = /"ok"\s*:\s*true/.test(v) && (/register/.test(location.pathname) || /新|注册/.test(v));
        emit(reg ? 'register' : 'login', '', '{}');
      }
      return origSet.apply(this, arguments);
    };
  } catch (e) {}

  // ---- 自动包装 XVCloud 关键方法：无需改每个页面即可捕获业务事件 ----
  function hookMethod(obj, name, handler) {
    if (!obj || typeof obj[name] !== 'function' || obj[name].__xvHooked) return;
    var orig = obj[name];
    function wrapped() {
      try { handler(arguments); } catch (e) {}
      return orig.apply(this, arguments);
    }
    wrapped.__xvHooked = true;
    obj[name] = wrapped;
  }
  function attachHooks() {
    var C = window.XVCloud; if (!C) return;
    hookMethod(C, 'addScore', function (a) { emit('game', String(a[0] || 'game'), JSON.stringify({ game: a[1], score: a[2] })); });
    hookMethod(C, 'submit', function (a) { var r = a[0] || {}; emit('submit', (r.title_cn || '档案'), '{}'); });
    hookMethod(C, 'register', function (a) { emit('register', String(a[0] || ''), '{}'); });
    hookMethod(C, 'login', function (a) { emit('login', String(a[0] || ''), '{}'); });
  }
  attachHooks();
  setTimeout(attachHooks, 400);

  // ---- 对外 API：供各页面显式上报 ----
  window.XVTrack = {
    emit: emit,
    event: function (kind, label, detail) { emit(kind, label, detail); },
    // 游戏
    game: function (name, score, detail) { emit('game', name, JSON.stringify({ score: score, detail: detail || '' })); },
    // AI 使用
    ai: function (feature, topic) { emit('ai', feature, JSON.stringify({ topic: (topic || '').slice(0, 80) })); },
    // 投稿/评论/投票
    content: function (action, title) { emit(action, (title || '').slice(0, 80), '{}'); },
    // 安装
    install: function (way) { emit('install', way || 'prompt', '{}'); }
  };

  // 首次 flush 延迟，确保 xv_cloud 已就绪
  setTimeout(flush, 1200);
})();
