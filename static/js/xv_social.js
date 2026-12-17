/* 玄帷 · 前端社交模拟层（静态只读站可用，署名玄编）
 * 目标：让登录/注册/投稿/投票/收藏/评论等交互在纯静态站上真正可用（数据存本机 localStorage），
 *       彻底消除原生表单 POST 造成的 HTTP 405 错误页。
 * 说明：这是演示级本地持久化，不跨设备、不构成真实服务端认证。
 */
(function () {
  'use strict';
  var NS = 'xuanveil:';
  function store(k, v) { try { localStorage.setItem(NS + k, JSON.stringify(v)); } catch (e) {} }
  function load(k, d) { try { var s = localStorage.getItem(NS + k); return s ? JSON.parse(s) : d; } catch (e) { return d; } }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]; }); }
  function toast(msg, type) {
    if (window.XVToast) return window.XVToast(msg, type || 'info');
    var b = document.getElementById('toastBox');
    if (!b) { b = document.createElement('div'); b.id = 'toastBox'; b.className = 'toast-box'; document.body.appendChild(b); }
    var t = document.createElement('div'); t.className = 'toast ' + (type || 'info'); t.textContent = msg; b.appendChild(t);
    setTimeout(function () { t.remove(); }, 2600);
  }

  /* ---------- 用户态 ---------- */
  function currentUser() { return load('user', null); }
  function levelOf(xp) {
    var levels = ['见习', '编纂', '守卫', '归档者', ' overseer'].map(function (s) { return s.trim(); });
    var lv = Math.min(levels.length - 1, Math.floor((xp || 0) / 100));
    return { name: levels[lv], num: lv + 1 };
  }
  function renderAuth() {
    var slot = document.getElementById('xv-auth-slot');
    if (!slot) return;
    var u = currentUser();
    if (!u) return; // 未登录：保留服务端渲染的默认（登录/注册链接）
    var lv = levelOf(u.xp);
    slot.innerHTML =
      '<a href="/notifications" title="通知" style="position:relative">🔔</a>' +
      '<a href="/favorites" title="收藏">★</a>' +
      '<a href="/u/' + esc(u.handle) + '" class="user-chip">' +
        '<span class="avatar-mini">' + esc((u.display_name || u.handle || '?').charAt(0)) + '</span>' +
        esc(u.display_name || u.handle) + '<small>Lv.' + lv.num + '</small>' +
      '</a>' +
      '<a href="javascript:;" id="xvLogout" title="登出">登出</a>';
    var lo = document.getElementById('xvLogout');
    if (lo) lo.addEventListener('click', function () {
      store('user', null);
      toast('已登出 / Logged out', 'info');
      setTimeout(function () { location.href = '/'; }, 500);
    });
  }

  /* ---------- 表单拦截 ---------- */
  function interceptLogin() {
    var f = document.querySelector('form[action="/login"]');
    if (!f) return;
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var handle = (f.querySelector('[name=handle]') || {}).value || '';
      var pass = (f.querySelector('[name=password]') || {}).value || '';
      if (!handle.trim() || !pass) { toast('请填写代号与密码', 'error'); return; }
      var users = load('users', {});
      var key = handle.trim().toLowerCase();
      var u = users[key];
      if (!u) { toast('未找到该代号，请先注册 / Not found', 'error'); return; }
      if (u.password !== pass) { toast('密码不匹配 / Wrong password', 'error'); return; }
      store('user', u);
      toast('接入成功，欢迎回来 / Welcome back', 'success');
      setTimeout(function () { location.href = '/'; }, 700);
    });
    // 无账号时快捷体验入口
    var tip = document.createElement('p');
    tip.style.cssText = 'margin-top:14px;font-size:12px;color:var(--ink-dim)';
    tip.innerHTML = '静态演示站：账号保存在本机浏览器。可<a href="javascript:;" id="xvDemoLogin" style="color:var(--blood)"> 一键体验登录 →</a>';
    f.parentNode.insertBefore(tip, f.nextSibling);
    var demo = document.getElementById('xvDemoLogin');
    if (demo) demo.addEventListener('click', function () {
      var u = { handle: 'observer', display_name: '匿名观测者', password: 'demo', xp: 120, role: 'observer' };
      var users = load('users', {}); users['observer'] = u; store('users', users); store('user', u);
      toast('已以访客身份接入', 'success');
      setTimeout(function () { location.href = '/'; }, 600);
    });
  }

  function interceptRegister() {
    var f = document.querySelector('form[action="/register"]');
    if (!f) return;
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var handle = (f.querySelector('[name=handle]') || {}).value || '';
      var display = (f.querySelector('[name=display_name]') || {}).value || '';
      var email = (f.querySelector('[name=email]') || {}).value || '';
      var pass = (f.querySelector('[name=password]') || {}).value || '';
      if (!/^[A-Za-z0-9_]{2,}$/.test(handle)) { toast('代号需为至少2位字母数字下划线', 'error'); return; }
      if (!display.trim()) { toast('请填写显示名', 'error'); return; }
      if (!pass) { toast('请填写密码', 'error'); return; }
      var users = load('users', {});
      if (users[handle.toLowerCase()]) { toast('该代号已存在', 'error'); return; }
      var u = { handle: handle, display_name: display, email: email, password: pass, xp: 0, role: 'observer' };
      users[handle.toLowerCase()] = u; store('users', users); store('user', u);
      toast('契约已签署，欢迎加入 / Welcome', 'success');
      setTimeout(function () { location.href = '/'; }, 800);
    });
  }

  function interceptSubmit() {
    var f = document.querySelector('form[action="/submit"]');
    if (!f) return;
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      if ((f.querySelector('[name=website]') || {}).value) return; // honeypot
      var body = {};
      Array.prototype.forEach.call(f.querySelectorAll('[name]'), function (el) {
        if (el.name !== 'website') body[el.name] = el.value;
      });
      if (!body.author || !body.title_cn || !body.body_cn) { toast('请填写必填项', 'error'); return; }
      var subs = load('submissions', []);
      body.id = 'S-' + Date.now(); body.status = 'pending'; body.ts = new Date().toISOString();
      subs.unshift(body); store('submissions', subs);
      var u = currentUser(); if (u) { u.xp = (u.xp || 0) + 30; store('user', u); }
      toast('已提交至编纂部（保存在本机）/ Submitted', 'success');
      f.reset();
    });
  }

  function interceptUpvoteForms() {
    document.querySelectorAll('form[action^="/community/upvote/"]').forEach(function (f) {
      f.addEventListener('submit', function (e) {
        e.preventDefault();
        var id = (f.getAttribute('action') || '').split('/').pop();
        var votes = load('upvotes', {});
        votes[id] = (votes[id] || 0) + 1; store('upvotes', votes);
        var btn = f.querySelector('button');
        if (btn) { var old = btn.textContent; btn.textContent = '▲ 已支持 (' + votes[id] + ')'; btn.disabled = true; setTimeout(function () { btn.textContent = old; btn.disabled = false; }, 1800); }
        toast('已记录支持（本机）/ Noted', 'success');
      });
    });
  }

  /* ---------- 拦截 fetch 动态 API，改为本地模拟 ---------- */
  function patchFetch() {
    var orig = window.fetch;
    window.fetch = function (url, opts) {
      var u = String(url);
      var method = ((opts && opts.method) || 'GET').toUpperCase();
      var jsonResp = function (obj, status) {
        return Promise.resolve(new Response(JSON.stringify(obj), {
          status: status || 200, headers: { 'Content-Type': 'application/json' }
        }));
      };
      // 收藏
      if (u.indexOf('/api/favorite') === 0) {
        var key = ((opts && opts.body) || '{}');
        var favs = load('favorites', []); favs.push(key); store('favorites', favs);
        toast('已收藏 / Favorited', 'success');
        return jsonResp({ ok: true, favorites: favs.length });
      }
      // 关注
      if (u.indexOf('/api/follow/') === 0) { toast('已关注 / Followed', 'success'); return jsonResp({ ok: true, following: true }); }
      // 评论
      if (u.indexOf('/api/comment') === 0 && method === 'POST') {
        var cs = load('comments', []);
        try { var b = JSON.parse((opts && opts.body) || '{}'); b.ts = new Date().toISOString(); cs.push(b); store('comments', cs); } catch (e) {}
        toast('评论已发布 / Posted', 'success'); return jsonResp({ ok: true, comments: cs.length });
      }
      // 点赞评论
      if (u.indexOf('/api/comment/upvote/') === 0) return jsonResp({ ok: true });
      // 剧情投票
      if (u.indexOf('/api/story/upvote/') === 0) {
        var bid = u.split('/').pop(); var sv = load('storyVotes', {}); sv[bid] = (sv[bid] || 0) + 1; store('storyVotes', sv);
        return jsonResp({ ok: true, upvotes: sv[bid] });
      }
      // 剧情投稿
      if (u.indexOf('/api/story/submit') === 0) { toast('剧情分支已提交（本机）', 'success'); return jsonResp({ ok: true }); }
      // 对辩投票
      if (u.indexOf('/api/duel/vote') === 0) {
        var dv = load('duelVotes', {}); var body = {};
        try { body = JSON.parse((opts && opts.body) || '{}'); } catch (e) {}
        var k = (body.topic || 'duel') + ':' + (body.stance || ''); dv[k] = (dv[k] || 0) + 1; store('duelVotes', dv);
        return jsonResp({ ok: true, tally: dv });
      }
      // 对战记录/排行
      if (u.indexOf('/api/arena/record') === 0) {
        var ab = load('arenaBattles', []); try { ab.push(JSON.parse((opts && opts.body) || '{}')); store('arenaBattles', ab); } catch (e) {}
        return jsonResp({ ok: true });
      }
      if (u.indexOf('/api/arena/board') === 0) {
        var board = load('arenaBattles', []).slice(-10).map(function (x, i) { return { rank: i + 1, name: x.winner || '匿名', score: 100 - i * 7 }; });
        return jsonResp({ ok: true, data: board });
      }
      // 签到
      if (u.indexOf('/api/checkin') === 0) {
        var uu = currentUser(); if (uu) { uu.xp = (uu.xp || 0) + 10; store('user', uu); }
        toast('签到成功 +10 XP', 'success'); return jsonResp({ ok: true, xp: uu ? uu.xp : 10 });
      }
      // 分析/日志/webhooks 等只读端点给安全空值
      if (u.indexOf('/api/analytics/') === 0) return jsonResp({ ok: true, distribution: {}, universes: [], trend7d: [] });
      if (u.indexOf('/api/admin/') === 0 || u.indexOf('/api/webhooks') === 0) return jsonResp({ ok: true, data: [] });
      return orig.apply(this, arguments);
    };
  }

  /* ---------- PWA 安装引导增强 ---------- */
  function enhanceInstall() {
    var btn = document.getElementById('installBtn');
    if (!btn) return;
    // 让 iOS/不支持 beforeinstallprompt 的浏览器点击时弹出图文指引
    var orig = window.XVInstall;
    window.XVInstall = function () {
      if (window.__xvDeferredPrompt) {
        window.__xvDeferredPrompt.prompt();
        window.__xvDeferredPrompt.userChoice.then(function (r) {
          if (r.outcome === 'accepted') toast('玄帷已安装 / Installed', 'success');
          window.__xvDeferredPrompt = null;
        });
        return;
      }
      showInstallGuide();
    };
    function showInstallGuide() {
      var box = document.createElement('div');
      box.style.cssText = 'position:fixed;inset:0;z-index:99999;background:rgba(0,0,0,.82);display:flex;align-items:center;justify-content:center;padding:20px';
      box.innerHTML =
        '<div style="max-width:420px;width:100%;background:#111318;border:1px solid #2a2d33;border-radius:14px;padding:24px;color:#e8e4db;font-family:inherit">' +
          '<div style="font-size:20px;font-weight:700;margin-bottom:6px">安装玄帷到主屏幕</div>' +
          '<div style="font-size:13px;color:#9a9aa2;margin-bottom:18px">像 App 一样全屏使用，支持离线浏览。</div>' +
          '<div style="font-size:14px;line-height:1.9">' +
            '<b>iPhone / iPad（Safari）</b><br>点击底部「分享」按钮 → 选择「添加到主屏幕」' +
            '<hr style="border:0;border-top:1px solid #2a2d33;margin:14px 0">' +
            '<b>安卓（Chrome / Edge）</b><br>点击右上角「⋮」菜单 → 选择「安装应用」或「添加到主屏幕」' +
            '<hr style="border:0;border-top:1px solid #2a2d33;margin:14px 0">' +
            '<b>电脑（Chrome / Edge）</b><br>点击地址栏右侧的「安装」图标 ⊕' +
          '</div>' +
          '<button id="xvGuideClose" style="margin-top:20px;width:100%;padding:12px;border:0;border-radius:8px;background:#b8272d;color:#fff;font-weight:700;font-size:14px;cursor:pointer">知道了 / GOT IT</button>' +
        '</div>';
      document.body.appendChild(box);
      document.getElementById('xvGuideClose').addEventListener('click', function () { box.remove(); });
      box.addEventListener('click', function (e) { if (e.target === box) box.remove(); });
    }
    // 衔接 enterprise.js 的 beforeinstallprompt
    window.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); window.__xvDeferredPrompt = e; });
  }

  function init() {
    patchFetch();
    renderAuth();
    interceptLogin();
    interceptRegister();
    interceptSubmit();
    interceptUpvoteForms();
    enhanceInstall();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
