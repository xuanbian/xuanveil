/* 玄帷 · 社交/同步层（署名玄编）
 * 常驻后端（Supabase）跨设备同步 + localStorage 离线缓存兜底。
 * 所有交互走 XVCloud；云端不可达时降级到本地，保证零 405、永不白屏。
 */
(function () {
  'use strict';
  var NS = 'xuanveil:';
  var CL = window.XVCloud;
  var HAS_CLOUD = !!(CL && CL.available && CL.available());

  function store(k, v) { try { localStorage.setItem(NS + k, JSON.stringify(v)); } catch (e) {} }
  function load(k, d) { try { var s = localStorage.getItem(NS + k); return s ? JSON.parse(s) : d; } catch (e) { return d; } }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]; }); }
  function toast(msg, type) {
    if (window.XVToast) return window.XVToast(msg, type || 'info');
    var b = document.getElementById('toastBox');
    if (!b) { b = document.createElement('div'); b.id = 'toastBox'; b.className = 'toast-box'; document.body.appendChild(b); }
    var t = document.createElement('div'); t.className = 'toast ' + (type || 'info'); t.textContent = msg; b.appendChild(t);
    setTimeout(function () { t.remove(); }, 2800);
  }

  /* ---------- 用户态（本地缓存，云端为准） ---------- */
  function currentUser() { return load('user', null); }
  function saveUser(u) { store('user', u); }
  function levelOf(xp) {
    var levels = ['见习', '编纂', '守卫', '归档者', ' overseer'].map(function (s) { return s.trim(); });
    var lv = Math.min(levels.length - 1, Math.floor((xp || 0) / 100));
    return { name: levels[lv], num: lv + 1 };
  }
  function renderAuth() {
    var slot = document.getElementById('xv-auth-slot');
    if (!slot) return;
    var u = currentUser();
    if (!u) return;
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
      saveUser(null);
      toast('已登出 / Logged out', 'info');
      setTimeout(function () { location.href = '/'; }, 400);
    });
  }
  // 云端登录态刷新（跨设备：另一设备登录后，XP 等以云端为准）
  function refreshUser() {
    var u = currentUser();
    if (!u || !HAS_CLOUD || !u.handle) return;
    CL.login(u.handle, u.__pw || '').then(function (r) {
      if (r && r.ok) { var merged = Object.assign({}, u, r); merged.__pw = u.__pw; saveUser(merged); renderAuth(); }
    }).catch(function () {});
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
      var btn = f.querySelector('button'); if (btn) { btn.disabled = true; btn.textContent = '接入中…'; }
      function localFallback() {
        var users = load('users', {}); var key = handle.trim().toLowerCase(); var u = users[key];
        if (!u || u.password !== pass) { toast('未找到该代号或密码不匹配（离线缓存）', 'error'); reset(); return; }
        u.__pw = pass; saveUser(u); toast('已接入（离线缓存）', 'success'); done();
      }
      function reset() { if (btn) { btn.disabled = false; btn.textContent = '接入'; } }
      function done() { setTimeout(function () { location.href = '/'; }, 600); }
      if (HAS_CLOUD) {
        CL.login(handle.trim(), pass).then(function (r) {
          if (r && r.ok) {
            r.__pw = pass; saveUser(r);
            // 同步云端用户到本地通讯录
            var users = load('users', {}); users[r.handle.toLowerCase()] = Object.assign({}, r, { password: pass }); store('users', users);
            toast('接入成功，欢迎回来 / Welcome back', 'success'); done();
          } else { toast((r && r.error) || '登录失败', 'error'); reset(); }
        }).catch(localFallback);
      } else localFallback();
    });
    var tip = document.createElement('p');
    tip.style.cssText = 'margin-top:14px;font-size:12px;color:var(--ink-dim)';
    tip.innerHTML = '跨设备云同步已启用。还没有账号？<a href="/register" style="color:var(--blood)"> 立即加入 →</a>';
    f.parentNode.insertBefore(tip, f.nextSibling);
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
      var btn = f.querySelector('button'); if (btn) { btn.disabled = true; btn.textContent = '签署中…'; }
      function localFallback() {
        var users = load('users', {});
        if (users[handle.toLowerCase()]) { toast('该代号已存在（离线缓存）', 'error'); reset(); return; }
        var u = { handle: handle, display_name: display, email: email, password: pass, xp: 0, role: 'observer', title: '观测员' };
        users[handle.toLowerCase()] = u; store('users', users); u.__pw = pass; saveUser(u);
        toast('契约已签署（离线缓存）', 'success'); done();
      }
      function reset() { if (btn) { btn.disabled = false; btn.textContent = '加入帷幕'; } }
      function done() { setTimeout(function () { location.href = '/'; }, 700); }
      if (HAS_CLOUD) {
        CL.register(handle, display, pass, email).then(function (r) {
          if (r && r.ok) {
            r.__pw = pass; saveUser(r);
            toast('契约已签署，欢迎加入 / Welcome', 'success'); done();
          } else { toast((r && r.error) || '注册失败', 'error'); reset(); }
        }).catch(localFallback);
      } else localFallback();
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
      var u = currentUser();
      var row = {
        author: body.author || (u && u.display_name) || '匿名',
        title_cn: body.title_cn, title_en: body.title_en || '',
        category: body.category || 'anomaly', universe: body.universe || 'xuanshu',
        body_cn: body.body_cn, body_en: body.body_en || '', tags: body.tags || '',
        status: u ? 'approved' : 'pending', source: 'web',
        uid: u && u.id ? u.id : null
      };
      function local(chineseMsg) {
        var subs = load('submissions', []);
        var b = Object.assign({}, row, { id: 'S-' + Date.now(), ts: new Date().toISOString() });
        subs.unshift(b); store('submissions', subs);
        if (u) { u.xp = (u.xp || 0) + 30; saveUser(u); refreshUserServerXp(); }
        toast(chineseMsg, 'success'); f.reset();
      }
      if (HAS_CLOUD) {
        CL.submit(row).then(function (r) {
          if (u) { u.xp = (u.xp || 0) + 30; saveUser(u); refreshUserServerXp(); }
          toast('已提交至编纂部，全站可见 / Submitted', 'success'); f.reset();
        }).catch(function () { local('已提交（离线缓存，联网后同步）'); });
      } else local('已提交至编纂部（本机）');
    });
  }

  function refreshUserServerXp() {
    var u = currentUser();
    if (!u || !HAS_CLOUD || !u.handle || !u.__pw) return;
    CL.login(u.handle, u.__pw).then(function (r) {
      if (r && r.ok) { var m = Object.assign({}, u, r); m.__pw = u.__pw; saveUser(m); renderAuth(); }
    }).catch(function () {});
  }

  function interceptUpvoteForms() {
    document.querySelectorAll('form[action^="/community/upvote/"]').forEach(function (f) {
      f.addEventListener('submit', function (e) {
        e.preventDefault();
        var id = (f.getAttribute('action') || '').split('/').pop();
        var votes = load('upvotes', {});
        votes[id] = (votes[id] || 0) + 1; store('upvotes', votes);
        var u = currentUser();
        if (HAS_CLOUD && u) {
          var voter = 'user:' + u.handle;
          CL.insert('votes', { voter: voter, target_type: 'submission', target_id: String(id) }).catch(function () {});
          CL.rpc('increment_upvote', { row_id: parseInt(id, 10) || 0 }).catch(function () {});
        }
        var btn = f.querySelector('button');
        if (btn) { var old = btn.textContent; btn.textContent = '▲ 已支持 (' + votes[id] + ')'; btn.disabled = true; setTimeout(function () { btn.textContent = old; btn.disabled = false; }, 1800); }
        toast('已记录支持 / Noted', 'success');
      });
    });
  }

  /* ---------- 拦截 fetch 动态 API，改为云端/本地 ---------- */
  function patchFetch() {
    var orig = window.fetch;
    window.fetch = function (url, opts) {
      var u = String(url);
      var method = ((opts && opts.method) || 'GET').toUpperCase();
      var jsonResp = function (obj, status) {
        return Promise.resolve(new Response(JSON.stringify(obj), { status: status || 200, headers: { 'Content-Type': 'application/json' } }));
      };
      var me = currentUser();
      var handle = me && me.handle ? me.handle : 'anon';

      // 收藏
      if (u.indexOf('/api/favorite') === 0) {
        var body = {}; try { body = JSON.parse((opts && opts.body) || '{}'); } catch (e) {}
        var row = { uid: handle, target_type: body.target_type || 'entry', target_id: String(body.target_id || body.id || '') };
        var favs = load('favorites', []); favs.push(row); store('favorites', favs);
        if (HAS_CLOUD) CL.insert('favorites', row).catch(function () {});
        toast('已收藏 / Favorited', 'success');
        return jsonResp({ ok: true, favorites: favs.length });
      }
      // 收藏列表（跨设备）
      if (u.indexOf('/api/favorites') === 0 && method === 'GET') {
        if (HAS_CLOUD) return CL.get('favorites', 'select=*&uid=eq.' + encodeURIComponent(handle))
          .then(function (r) { return jsonResp({ ok: true, favorites: r }); })
          .catch(function () { return jsonResp({ ok: true, favorites: load('favorites', []) }); });
        return jsonResp({ ok: true, favorites: load('favorites', []) });
      }
      // 关注
      if (u.indexOf('/api/follow/') === 0) {
        var f = u.split('/').pop();
        if (HAS_CLOUD) CL.insert('follows', { follower: handle, followee: f }).catch(function () {});
        toast('已关注 / Followed', 'success'); return jsonResp({ ok: true, following: true });
      }
      // 评论
      if (u.indexOf('/api/comment') === 0 && method === 'POST') {
        var cb = {}; try { cb = JSON.parse((opts && opts.body) || '{}'); } catch (e) {}
        var crow = { uid: me && me.id ? me.id : null, author: cb.author || handle, target_type: cb.target_type || 'entry',
          target_id: String(cb.target_id || ''), body: cb.body || '' };
        var cs = load('comments', []); cs.push(crow); store('comments', cs);
        if (HAS_CLOUD) CL.insert('comments', crow).catch(function () {});
        toast('评论已发布 / Posted', 'success'); return jsonResp({ ok: true, comments: cs.length });
      }
      if (u.indexOf('/api/comment/upvote/') === 0) { return jsonResp({ ok: true }); }
      // 剧情投票
      if (u.indexOf('/api/story/upvote/') === 0) {
        var bid = u.split('/').pop(); var sv = load('storyVotes', {}); sv[bid] = (sv[bid] || 0) + 1; store('storyVotes', sv);
        if (HAS_CLOUD) CL.insert('story_votes', { voter: handle, branch_id: parseInt(bid, 10) || 0 }).catch(function () {});
        return jsonResp({ ok: true, upvotes: sv[bid] });
      }
      // 剧情投稿
      if (u.indexOf('/api/story/submit') === 0) {
        var sb = {}; try { sb = JSON.parse((opts && opts.body) || '{}'); } catch (e) {}
        if (HAS_CLOUD) CL.insert('story_branches', { author: sb.author || handle, line_id: sb.line_id || 'main',
          title: sb.title || '', body: sb.body || '', uid: me && me.id ? me.id : null }).catch(function () {});
        toast('剧情分支已提交，全站可见', 'success'); return jsonResp({ ok: true });
      }
      // 对辩投票
      if (u.indexOf('/api/duel/vote') === 0) {
        var db = {}; try { db = JSON.parse((opts && opts.body) || '{}'); } catch (e) {}
        var dv = load('duelVotes', {}); var k = (db.topic || 'duel') + ':' + (db.stance || ''); dv[k] = (dv[k] || 0) + 1; store('duelVotes', dv);
        if (HAS_CLOUD) CL.insert('duel_votes', { voter: handle, topic: db.topic || 'duel', stance: db.stance || '' }).catch(function () {});
        return jsonResp({ ok: true, tally: dv });
      }
      // 对战记录
      if (u.indexOf('/api/arena/record') === 0) {
        var ab = load('arenaBattles', []); var rb = {}; try { rb = JSON.parse((opts && opts.body) || '{}'); } catch (e) {}
        ab.push(rb); store('arenaBattles', ab);
        if (HAS_CLOUD) CL.insert('arena_battles', { uid: me && me.id ? me.id : null, a_id: rb.a || '', b_id: rb.b || '',
          winner: rb.winner || '', a_name: rb.a_name || '', b_name: rb.b_name || '' }).catch(function () {});
        return jsonResp({ ok: true });
      }
      // 排行榜（云端）
      if (u.indexOf('/api/arena/board') === 0) {
        if (HAS_CLOUD) return CL.get('arena_battles', 'select=winner,created_at&order=created_at.desc&limit=20')
          .then(function (r) { var tally = {}; (r || []).forEach(function (x) { tally[x.winner] = (tally[x.winner] || 0) + 1; });
            var board = Object.keys(tally).map(function (n) { return { name: n, wins: tally[n] }; }).sort(function (a, b) { return b.wins - a.wins; }).slice(0, 10);
            return jsonResp({ ok: true, board: board }); })
          .catch(function () { return jsonResp({ ok: true, board: [] }); });
        return jsonResp({ ok: true, board: [] });
      }
      // 游戏积分上报（核心：跨设备排行榜）
      if (u.indexOf('/api/score') === 0 && method === 'POST') {
        var sc = {}; try { sc = JSON.parse((opts && opts.body) || '{}'); } catch (e) {}
        var game = sc.game || 'game', score = parseInt(sc.score, 10) || 0;
        var ls = load('scores', {}); ls[game] = Math.max(ls[game] || 0, score); store('scores', ls);
        if (me) { me.xp = (me.xp || 0) + Math.min(score, 50); saveUser(me); refreshUserServerXp(); }
        var p = HAS_CLOUD ? CL.addScore(handle, game, score, sc.detail || '') : Promise.resolve({ ok: true });
        return p.then(function () { return jsonResp({ ok: true, best: ls[game], cloud: HAS_CLOUD }); }).catch(function () { return jsonResp({ ok: true, best: ls[game], cloud: false }); });
      }
      // 游戏排行榜
      if (u.indexOf('/api/leaderboard') === 0) {
        var g = (u.split('game=')[1] || 'memory').split('&')[0];
        if (HAS_CLOUD) return CL.leaderboard(g, 10).then(function (r) { return jsonResp({ ok: true, board: r }); })
          .catch(function () { return jsonResp({ ok: true, board: [] }); });
        return jsonResp({ ok: true, board: [] });
      }
      // 签到
      if (u.indexOf('/api/checkin') === 0) {
        if (me) { me.xp = (me.xp || 0) + 10; saveUser(me); refreshUserServerXp(); }
        toast('签到成功 +10 XP', 'success'); return jsonResp({ ok: true, xp: me ? me.xp : 10 });
      }
      // 只读端点安全空值
      if (u.indexOf('/api/analytics/') === 0) return jsonResp({ ok: true, distribution: {}, universes: [], trend7d: [] });
      if (u.indexOf('/api/admin/') === 0 || u.indexOf('/api/webhooks') === 0) return jsonResp({ ok: true, data: [] });
      return orig.apply(this, arguments);
    };
  }

  /* ---------- PWA 安装引导增强 ---------- */
  function enhanceInstall() {
    // 延迟到 load：确保 enterprise.js 定义的 XVInstall 已就位后再增强（脚本顺序无关）
    function bind() {
      var btn = document.getElementById('installBtn');
      if (!btn) return;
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
    }
    if (document.readyState === 'complete') setTimeout(bind, 0);
    else window.addEventListener('load', bind);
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
    window.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); window.__xvDeferredPrompt = e; });
  }

  // 兜底：捕获阶段阻止原生表单 POST 到静态路径（仅当专属拦截器尚未就绪时生效）
  var ready = false;
  document.addEventListener('submit', function (e) {
    if (ready) return;
    var f = e.target;
    if (!f || f.tagName !== 'FORM') return;
    var action = (f.getAttribute('action') || '');
    if (/^\/(login|register|submit|community\/upvote\/)/.test(action) && (f.getAttribute('method') || '').toLowerCase() === 'post') {
      e.preventDefault();
      toast('交互引擎加载中，请稍候重试', 'info');
    }
  }, true); // 捕获阶段，先于冒泡监听器

  function init() {
    patchFetch();
    renderAuth();
    refreshUser();
    interceptLogin();
    interceptRegister();
    interceptSubmit();
    interceptUpvoteForms();
    enhanceInstall();
    ready = true;
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();

  // 暴露给游戏页：上报分数 / 读排行榜
  window.XVGame = {
    score: function (game, score, detail) {
      return window.fetch('/api/score', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ game: game, score: score, detail: detail }) })
        .then(function (r) { return r.json(); });
    },
    leaderboard: function (game) {
      return window.fetch('/api/leaderboard?game=' + encodeURIComponent(game)).then(function (r) { return r.json(); });
    },
    user: currentUser
  };
})();
