/* 玄帷 · 访问口令门禁（署名玄编）
 * 保护观测台等敏感数据：Worker 侧校验 X-AV-Code 头，前端持有会话口令。
 * 未配置口令 / 本地预览：探测返回非 401 时自动放行，不影响开发。
 */
(function () {
  'use strict';
  if (window.__XV_GATE_LOADED) return;
  window.__XV_GATE_LOADED = true;

  var STORE = 'xv_gate_code';
  function getCode() { try { return sessionStorage.getItem(STORE) || ''; } catch (e) { return ''; } }
  function setCode(c) { try { sessionStorage.setItem(STORE, c); } catch (e) {} }
  function clearCode() { try { sessionStorage.removeItem(STORE); } catch (e) {} }

  // 全局注入：所有同源 Supabase 代理请求附带会话口令
  var origFetch = window.fetch;
  window.fetch = function (input, opts) {
    var url = typeof input === 'string' ? input : (input && input.url) || '';
    // 同源代理或 Supabase 直连兜底：敏感请求都附带会话口令，供 Worker / RLS 双重校验
    var isSb = url.indexOf('/api/sb/') === 0 || /^https:\/\/[a-z0-9]+\.supabase\.co\/rest\/v1\//i.test(url);
    if (window.XVCloud && isSb) {
      var c = getCode();
      if (c) {
        opts = opts || {};
        var h;
        try { h = new Headers(opts.headers || {}); } catch (e) { h = Object.assign({}, opts.headers || {}); }
        if (h.set) h.set('X-AV-Code', c); else h['X-AV-Code'] = c;
        opts = Object.assign({}, opts, { headers: h });
        input = url; // 统一成字符串，避免 Request 对象 headers 只读
      }
    }
    return origFetch.apply(this, [input, opts]);
  };

  function probe(code) {
    // P2：无口令直接判定未解锁，绝不在未解锁时发探测请求（避免无谓 401 与暴露 Supabase 端点）
    if (!code) { clearCode(); return Promise.resolve('deny'); }
    if (!window.XVCloud || !window.XVCloud.rpc) { setCode(code); return Promise.resolve('pass'); }
    setCode(code);
    // 仅走同源代理，禁止直连回退暴露真实 Supabase URL
    var url = '/api/sb/rpc/xv_admin_overview';
    var c = code;
    return fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'apikey': (window.XVCloud.cfg && window.XVCloud.cfg.anon) || '', 'X-AV-Code': c },
      body: '{}', cache: 'no-store'
    }).then(function (r) {
      if (r.status === 401) return 'deny';
      if (r.ok) return 'pass';
      return 'deny';
    }).catch(function () { return 'pass'; });
  }

  var style = document.createElement('style');
  style.textContent = [
    '#xvGateOverlay{position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;justify-content:center;padding:20px;background:radial-gradient(circle at 50% 40%,rgba(28,0,4,.97),rgba(0,0,0,.99) 72%)}',
    '.xvg-card{position:relative;width:min(430px,100%);background:linear-gradient(155deg,#151116,#09080a);border:1px solid #3a1c20;padding:40px 32px;text-align:center;box-shadow:0 30px 90px rgba(0,0,0,.85)}',
    '.xvg-sigil{width:62px;height:62px;margin:0 auto 18px;display:grid;place-items:center;font-family:var(--serif,serif);font-size:30px;color:#e5343d;border:1px solid #b8272d;transform:rotate(45deg)}',
    '.xvg-sigil span{transform:rotate(-45deg)}',
    '.xvg-kicker{font-family:var(--mono,monospace);font-size:10px;letter-spacing:.2em;color:#b8272d;margin-bottom:10px}',
    '.xvg-card h2{font-family:var(--serif,serif);font-size:24px;color:#e8e4db;margin:0 0 10px}',
    '.xvg-card p{font-size:13px;color:#8c8780;line-height:1.9;margin:0 0 22px}',
    '#xvGateInput{width:100%;box-sizing:border-box;background:#0a090b;border:1px solid #3a1c20;color:#e8e4db;padding:13px 14px;font-family:var(--mono,monospace);font-size:14px;outline:none;transition:border-color .2s}',
    '#xvGateInput:focus{border-color:#e5343d}',
    '.xvg-go{width:100%;margin-top:14px;background:linear-gradient(135deg,#e5343d,#8b141a);color:#fff;border:1px solid #e5343d;padding:13px;font-family:var(--serif,serif);font-size:15px;font-weight:700;cursor:pointer}',
    '.xvg-go:disabled{opacity:.6;cursor:wait}',
    '.xvg-msg{display:block;min-height:16px;color:#e5343d;font-size:12px;margin-top:8px}',
    '.xvg-back{display:inline-block;margin-top:14px;color:#8c8780;font-size:12px;text-decoration:none}',
    '.xvg-back:hover{color:#e5343d}',
    '.xvg-foot{margin-top:16px;font-family:var(--mono,monospace);font-size:10px;color:#555;letter-spacing:.04em}'
  ].join('');
  document.head.appendChild(style);

  function showGate(onPass) {
    var box = document.createElement('div');
    box.id = 'xvGateOverlay';
    box.innerHTML = '<div class="xvg-card">' +
      '<div class="xvg-sigil"><span>玄</span></div>' +
      '<div class="xvg-kicker">[ RESTRICTED ACCESS / 受限访问 ]</div>' +
      '<h2>观测台 · 访问口令</h2>' +
      '<p>此处实时呈现全站访客与编纂者数据。<br>请输入站长设定的访问口令以继续。</p>' +
      '<input id="xvGateInput" type="password" placeholder="访问口令 / ACCESS CODE" autocomplete="off">' +
      '<span class="xvg-msg" id="xvGateMsg"></span>' +
      '<button class="xvg-go" id="xvGateGo">解锁 / UNLOCK</button><br>' +
      '<a href="/" class="xvg-back">← 返回首页</a>' +
      '<div class="xvg-foot">PASSWORD PROTECTED · 署名玄编</div></div>';
    document.body.appendChild(box);
    var input = document.getElementById('xvGateInput');
    var go = document.getElementById('xvGateGo');
    var msg = document.getElementById('xvGateMsg');
    function submit() {
      var code = (input.value || '').trim();
      if (!code) { msg.textContent = '请输入访问口令'; return; }
      go.disabled = true; go.textContent = '校验中…'; msg.textContent = '';
      probe(code).then(function (result) {
        if (result === 'deny') {
          clearCode(); msg.textContent = '口令不正确，请重试';
          go.disabled = false; go.textContent = '解锁 / UNLOCK'; input.value = ''; input.focus();
        } else {
          setCode(code); box.remove();
          try { document.dispatchEvent(new CustomEvent('xv:gate-unlocked')); } catch (e) {}
          onPass && onPass();
        }
      });
    }
    go.addEventListener('click', submit);
    input.addEventListener('keydown', function (e) { if (e.key === 'Enter') submit(); });
    setTimeout(function () { try { input.focus(); } catch (e) {} }, 60);
  }

  window.XVGate = {
    token: getCode,
    isUnlocked: function () { return !!getCode(); },
    lock: function () { clearCode(); location.reload(); },
    require: function (onPass) {
      var c = getCode();
      probe(c).then(function (result) {
        if (result === 'deny') showGate(onPass);
        else onPass && onPass();
      });
    }
  };
})();
