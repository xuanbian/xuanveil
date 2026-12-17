/* 玄帷 · 常驻后端云同步层（署名玄编）
 * 优选同源代理 /api/sb/*，失败回退 Supabase REST 直连。
 * 提供：注册/登录、表 CRUD、RPC、排行榜。all async, Promise based.
 */
(function () {
  'use strict';

  // Supabase 公开配置（anon key 可公开，安全由 RLS 保证）
  var URL = '__SUPABASE_URL__';
  var ANON = '__SUPABASE_ANON__';
  var PREFIX = '/rest/v1/';

  // 同源代理映射：/api/sb/<table|rpc>/... → 后端
  function useProxy() { return true; } // 始终优先同源代理，失败自动回退直连

  function buildUrl(path) {
    // path 形如 "submissions?select=..." 或 "rpc/xv_login"
    return useProxy() ? ('/api/sb/' + path) : (URL + PREFIX + path);
  }

  function headers(extra) {
    var h = { 'Content-Type': 'application/json', 'apikey': ANON, 'Authorization': 'Bearer ' + ANON };
    if (extra) for (var k in extra) h[k] = extra[k];
    return h;
  }

  function request(method, path, body, prefer) {
    var url = buildUrl(path);
    var opts = {
      method: method,
      headers: headers(prefer ? { 'Prefer': prefer } : null),
      cache: 'no-store'
    };
    if (body !== undefined && body !== null) opts.body = JSON.stringify(body);

    function direct() {
      var u2 = URL + PREFIX + path;
      var o2 = { method: method, headers: headers(prefer ? { 'Prefer': prefer } : null) };
      if (body !== undefined && body !== null) o2.body = JSON.stringify(body);
      return fetch(u2, o2).then(function (r) { return parse(r); });
    }
    return fetch(url, opts).then(function (r) {
      // 代理不可用（404 非 JSON / 5xx）时回退直连
      var ct = r.headers && r.headers.get && r.headers.get('content-type') || '';
      if ((r.status === 404 || r.status === 405 || r.status >= 500) && ct.indexOf('application/json') < 0) {
        return direct();
      }
      return parse(r);
    }).catch(function () { return direct(); });
  }

  function parse(r) {
    return r.text().then(function (txt) {
      var data;
      try { data = JSON.parse(txt); } catch (e) { data = null; }
      if (!r.ok) {
        var err = new Error('HTTP ' + r.status);
        err.status = r.status; err.data = data; err.raw = txt;
        throw err;
      }
      return data;
    });
  }

  var API = {
    cfg: { url: URL, anon: ANON },
    // 原始请求
    request: request,
    // 读表：table, query如 "select=*&limit=10"
    get: function (table, query) { return request('GET', table + (query ? '?' + query : ''), null, null); },
    // 插行
    insert: function (table, row) { return request('POST', table, row, 'return=representation'); },
    // 更新
    update: function (table, query, row) { return request('PATCH', table + (query ? '?' + query : ''), row, 'return=representation'); },
    // 删除
    remove: function (table, query) { return request('DELETE', table + (query ? '?' + query : ''), null, null); },
    // RPC
    rpc: function (name, params) { return request('POST', 'rpc/' + name, params || {}, null); },
    // 语义封装
    register: function (handle, display, password, email) {
      return API.rpc('xv_register', { p_handle: handle, p_display: display, p_password: password, p_email: email || '' })
        .then(function (r) { return Array.isArray(r) ? r[0] : r; });
    },
    login: function (handle, password) {
      return API.rpc('xv_login', { p_handle: handle, p_password: password })
        .then(function (r) { return Array.isArray(r) ? r[0] : r; });
    },
    submit: function (row) { return API.insert('submissions', row).then(function (r) { return Array.isArray(r) ? r[0] : r; }); },
    addScore: function (player, game, score, detail) {
      return API.rpc('xv_add_score', { p_player: player, p_game: game, p_score: score, p_detail: detail || '' })
        .then(function (r) { return Array.isArray(r) ? r[0] : r; });
    },
    leaderboard: function (game, limit) {
      return API.get('game_scores', 'select=player,score,detail,created_at&game=eq.' + encodeURIComponent(game) + '&order=score.desc&limit=' + (limit || 10));
    },
    available: function () { return !!(URL && ANON && URL.indexOf('__') !== 0); }
  };

  window.XVCloud = API;
})();
