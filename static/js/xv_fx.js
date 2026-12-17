/* 玄帷 · T0 视觉与交互引擎（署名玄编）
 * 模块：页面转场 / 滚动显现 / 视差 / 磁吸按钮 / 光标拖尾 / 数字滚动 / 打字机 / 突脸惊吓
 * 原则：不阻塞关键交互、尊重 prefers-reduced-motion、可开关、失败静默。
 */
(function () {
  'use strict';
  if (window.__XV_FX_LOADED) return;
  window.__XV_FX_LOADED = true;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ioSupported = 'IntersectionObserver' in window;

  /* ---------- 注入样式 ---------- */
  var css = document.createElement('style');
  css.textContent = [
    '.xv-reveal{opacity:0;transform:translateY(26px);transition:opacity .7s cubic-bezier(.2,.7,.2,1),transform .7s cubic-bezier(.2,.7,.2,1)}',
    '.xv-reveal.in{opacity:1;transform:none}',
    '.xv-reveal[data-d="1"]{transition-delay:.08s}.xv-reveal[data-d="2"]{transition-delay:.16s}.xv-reveal[data-d="3"]{transition-delay:.24s}',
    '@keyframes xvPageIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}',
    '#main-content{animation:xvPageIn .5s cubic-bezier(.2,.7,.2,1) both}',
    '.xv-mag{transition:transform .25s cubic-bezier(.2,.7,.2,1);will-change:transform}',
    '#xvCursor{position:fixed;left:0;top:0;width:8px;height:8px;border-radius:50%;background:var(--blood-bright,#e5343d);pointer-events:none;z-index:100010;mix-blend-mode:screen;box-shadow:0 0 14px rgba(229,52,61,.8);transform:translate(-50%,-50%);transition:width .18s,height .18s,opacity .3s;opacity:0}',
    '#xvCursor.big{width:34px;height:34px;background:rgba(229,52,61,.25);border:1px solid var(--blood-bright,#e5343d)}',
    '.xv-parallax{will-change:transform}',
    /* 突脸 */
    '#xvScare{position:fixed;inset:0;z-index:100050;display:none;align-items:center;justify-content:center;background:radial-gradient(circle at 50% 45%,rgba(120,0,8,.55),rgba(0,0,0,.96) 70%);pointer-events:auto;cursor:pointer}',
    '#xvScare.show{display:flex;animation:xvScareIn .09s steps(2) 1}',
    '@keyframes xvScareIn{from{opacity:0;transform:scale(1.3)}to{opacity:1;transform:scale(1)}}',
    '#xvScare .face{width:min(78vw,560px);height:min(78vw,560px);filter:drop-shadow(0 0 40px rgba(229,52,61,.6));animation:xvScareShake .12s infinite}',
    '@keyframes xvScareShake{0%{transform:translate(0,0) rotate(0)}25%{transform:translate(-6px,3px) rotate(-1deg)}50%{transform:translate(5px,-4px) rotate(1deg)}75%{transform:translate(-3px,-2px) rotate(0)}100%{transform:translate(4px,3px) rotate(-1deg)}}',
    '#xvScare .flash{position:absolute;inset:0;background:#fff;opacity:0;animation:xvFlash .5s ease-out}',
    '@keyframes xvFlash{0%{opacity:.9}100%{opacity:0}}',
    '#xvScare .skip{position:absolute;bottom:8%;font-family:var(--mono);font-size:12px;color:#fff;opacity:.55;letter-spacing:.2em}',
    /* 设置面板 */
    '#xvFxBtn{position:fixed;left:14px;bottom:14px;z-index:100040;width:40px;height:40px;border-radius:50%;background:var(--panel);border:1px solid var(--line);color:var(--ink-dim);display:grid;place-items:center;cursor:pointer;font-size:17px;box-shadow:0 6px 20px rgba(0,0,0,.5);transition:transform .2s,color .2s}',
    '#xvFxBtn:hover{transform:rotate(45deg);color:var(--blood-bright)}',
    '#xvFxPanel{position:fixed;left:14px;bottom:62px;z-index:100041;width:230px;background:var(--panel);border:1px solid var(--line);padding:16px;display:none;font-family:var(--mono);font-size:12px;box-shadow:0 12px 40px rgba(0,0,0,.6)}',
    '#xvFxPanel.open{display:block;animation:xvPageIn .2s}',
    '#xvFxPanel h4{color:var(--bone);font-size:12px;letter-spacing:.12em;margin-bottom:12px}',
    '.xv-fx-row{display:flex;justify-content:space-between;align-items:center;padding:7px 0;border-bottom:1px solid var(--line);color:var(--ink-dim)}',
    '.xv-fx-row b{color:var(--bone)}',
    '.xv-fx-sw{width:36px;height:19px;border-radius:20px;background:#333;position:relative;cursor:pointer;transition:background .2s;flex-shrink:0}',
    '.xv-fx-sw::after{content:"";position:absolute;left:2px;top:2px;width:15px;height:15px;border-radius:50%;background:#999;transition:transform .2s,background .2s}',
    '.xv-fx-sw.on{background:var(--blood)}.xv-fx-sw.on::after{transform:translateX(17px);background:#fff}',
    /* 故障闪屏 */
    '#xvGlitch{position:fixed;inset:0;z-index:100048;pointer-events:none;display:none;mix-blend-mode:screen;background:repeating-linear-gradient(0deg,rgba(229,52,61,.14) 0,rgba(229,52,61,.14) 2px,transparent 2px,transparent 5px)}',
    '#xvGlitch.show{display:block;animation:xvGlitchAnim .45s steps(3) 1}',
    '@keyframes xvGlitchAnim{0%{opacity:0;transform:translateX(-8px)}20%{opacity:1;transform:translateX(9px)}40%{opacity:.6;transform:translateX(-6px)}60%{opacity:1;transform:translateX(5px)}100%{opacity:0;transform:none}}',
    /* 低语文字闪现 */
    '#xvWhisper{position:fixed;z-index:100047;pointer-events:none;color:var(--blood-bright,#e5343d);font-family:var(--serif);font-size:clamp(18px,3vw,34px);font-weight:900;letter-spacing:.3em;opacity:0;text-shadow:0 0 20px rgba(229,52,61,.7);white-space:nowrap}',
    '#xvWhisper.show{animation:xvWhisperAnim 1.6s ease-out 1}',
    '@keyframes xvWhisperAnim{0%{opacity:0;transform:scale(1.1)}15%{opacity:.85}60%{opacity:.5}100%{opacity:0;transform:scale(.96)}}',
    /* 血色氛围呼吸 */
    '#xvBloodHaze{position:fixed;inset:0;z-index:9997;pointer-events:none;background:radial-gradient(ellipse at 50% 120%,rgba(184,0,10,.18),transparent 55%);opacity:0;transition:opacity 1s}',
    '#xvBloodHaze.on{opacity:1;animation:xvHazeBreath 7s ease-in-out infinite}',
    '@keyframes xvHazeBreath{50%{opacity:.45}}',
    /* 全站渐晕边框 */
    '#xvVig{position:fixed;inset:0;z-index:9996;pointer-events:none;box-shadow:inset 0 0 180px rgba(0,0,0,.7),inset 0 0 60px rgba(120,0,10,.12)}'
  ].join('\n');
  document.head.appendChild(css);

  var cfg = { reveal: true, parallax: true, magnetic: true, cursor: false, scare: true, glitch: true, whisper: true, haze: true };
  try { var s = localStorage.getItem('xv_fx'); if (s) { var o = JSON.parse(s); for (var k in o) if (k in cfg) cfg[k] = o[k]; } } catch (e) {}
  function save() { try { localStorage.setItem('xv_fx', JSON.stringify(cfg)); } catch (e) {} }

  /* ---------- 滚动显现 ---------- */
  if (cfg.reveal && ioSupported && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { threshold: 0.08, rootMargin: '0px 0px -40px 0px' });
    function observe() {
      document.querySelectorAll('section h1,section h2,.section-title,.card-panel,.ar-card,.ns-story,.ins-card,.dash-card,.chart-box,.ins-features div,.forge-card,.id-card').forEach(function (el, i) {
        if (!el.classList.contains('xv-reveal')) { el.classList.add('xv-reveal'); el.setAttribute('data-d', (i % 3) + 1); io.observe(el); }
      });
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setTimeout(observe, 60); });
    else setTimeout(observe, 60);
    window.__XVObserve = observe;
  }

  /* ---------- 视差（hero 元素，节流 rAF）---------- */
  if (cfg.parallax && !reduce) {
    var ticking = false;
    window.addEventListener('scroll', function () {
      if (ticking) return; ticking = true;
      requestAnimationFrame(function () {
        var y = window.scrollY;
        var els = document.querySelectorAll('.ins-glow,.ar-hero,.forge-hero,.hero-visual,.ns-hero-art');
        els.forEach(function (el) { var d = parseFloat(el.getAttribute('data-px') || '0.12'); el.style.transform = 'translateY(' + (y * d) + 'px)'; });
        ticking = false;
      });
    }, { passive: true });
  }

  /* ---------- 磁吸按钮 ---------- */
  if (cfg.magnetic && !reduce && window.matchMedia('(pointer:fine)').matches) {
    document.addEventListener('mousemove', function (e) {
      var el = e.target.closest('.ins-btn-main,.btn-filled,.util-btn,.ar-start,.ns-btn');
      if (!el || !el.classList) return;
      if (!el.classList.contains('xv-mag')) el.classList.add('xv-mag');
      var r = el.getBoundingClientRect();
      var dx = (e.clientX - (r.left + r.width / 2)) * 0.18;
      var dy = (e.clientY - (r.top + r.height / 2)) * 0.28;
      el.style.transform = 'translate(' + dx + 'px,' + dy + 'px)';
    });
    document.addEventListener('mouseout', function (e) {
      var el = e.target.closest && e.target.closest('.xv-mag');
      if (el) el.style.transform = '';
    });
  }

  /* ---------- 光标拖尾 ---------- */
  var cursorEl = null;
  if (cfg.cursor && !reduce && window.matchMedia('(pointer:fine)').matches) {
    cursorEl = document.createElement('div'); cursorEl.id = 'xvCursor'; document.body.appendChild(cursorEl);
    var cx = 0, cy = 0, tx = 0, ty = 0;
    document.addEventListener('mousemove', function (e) { tx = e.clientX; ty = e.clientY; cursorEl.style.opacity = '1'; }, { passive: true });
    (function loop() { cx += (tx - cx) * 0.2; cy += (ty - cy) * 0.2; if (cursorEl) cursorEl.style.transform = 'translate(' + (cx - 4) + 'px,' + (cy - 4) + 'px)'; requestAnimationFrame(loop); })();
    document.addEventListener('mouseover', function (e) { if (e.target.closest('a,button,[onclick]')) cursorEl.classList.add('big'); });
    document.addEventListener('mouseout', function (e) { if (e.target.closest('a,button,[onclick]')) cursorEl.classList.remove('big'); });
  }

  /* ---------- 数字滚动 ---------- */
  if (ioSupported && !reduce) {
    var nio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target, target = parseFloat(el.getAttribute('data-count'));
        if (isNaN(target)) return;
        var start = performance.now(), dur = 1100;
        (function step(t) {
          var p = Math.min(1, (t - start) / dur), e = 1 - Math.pow(1 - p, 3);
          el.textContent = Math.round(target * e);
          if (p < 1) requestAnimationFrame(step);
        })(start);
        nio.unobserve(el);
      });
    }, { threshold: 0.5 });
    function observeNums() { document.querySelectorAll('[data-count]').forEach(function (el) { nio.observe(el); }); }
    setTimeout(observeNums, 100);
  }

  /* ---------- 打字机（元素加 data-type 属性，值为文本）---------- */
  if (!reduce) {
    function typeIt(el) {
      var text = el.getAttribute('data-type') || el.textContent;
      var speed = parseInt(el.getAttribute('data-speed') || '38', 10);
      el.textContent = ''; var i = 0;
      (function step() { if (i <= text.length) { el.textContent = text.slice(0, i++) + '▍'; setTimeout(step, speed); } else { el.textContent = text; } })();
    }
    if (ioSupported) {
      var tio = new IntersectionObserver(function (es) { es.forEach(function (en) { if (en.isIntersecting && !en.target.dataset.typed) { en.target.dataset.typed = '1'; typeIt(en.target); tio.unobserve(en.target); } }); }, { threshold: 0.4 });
      setTimeout(function () { document.querySelectorAll('[data-type]').forEach(function (el) { tio.observe(el); }); }, 100);
    }
  }

  /* ---------- 突脸惊吓（可开关；仅叙事/探索场景低频触发）---------- */
  var scarePaths = /^\/(explore|game|nights|story|archive\/|duel|saga|oracle)/;
  var faceSVG = '<svg class="face" viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">' +
    '<defs><radialGradient id="ey" cx="50%" cy="45%"><stop offset="0" stop-color="#fff"/><stop offset="35%" stop-color="#ff5b5b"/><stop offset="100%" stop-color="#4a0004"/></radialGradient>' +
    '<filter id="fx"><feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="3"/><feDisplacementMap in="SourceGraphic" scale="8"/></filter></defs>' +
    '<g filter="url(#fx)"><ellipse cx="100" cy="105" rx="78" ry="92" fill="#0a0505"/>' +
    '<ellipse cx="70" cy="92" rx="27" ry="20" fill="url(#ey)"/><ellipse cx="130" cy="92" rx="27" ry="20" fill="url(#ey)"/>' +
    '<circle cx="70" cy="92" r="9" fill="#000"/><circle cx="130" cy="92" r="9" fill="#000"/>' +
    '<path d="M60 140 Q100 118 140 140 Q100 172 60 140Z" fill="#1a0606" stroke="#7a0a0a" stroke-width="2"/>' +
    '<path d="M72 140 L80 152 L88 140 M112 140 L120 152 L128 140" stroke="#fff" stroke-width="3" fill="none"/>' +
    '</g></svg>';
  function buildScare() {
    var box = document.createElement('div'); box.id = 'xvScare';
    box.innerHTML = '<div class="flash"></div>' + faceSVG + '<div class="skip">点击任意处关闭 / TAP TO CLOSE</div>';
    document.body.appendChild(box);
    box.addEventListener('click', closeScare);
    return box;
  }
  function closeScare() { var b = document.getElementById('xvScare'); if (b) b.classList.remove('show'); }
  window.XVScare = function () {
    if (!cfg.scare) return;
    var b = document.getElementById('xvScare') || buildScare();
    b.classList.add('show');
    try { XVTrack && XVTrack.event('scare_shown', location.pathname); } catch (e) {}
    setTimeout(closeScare, 1400);
  };
  if (cfg.scare && scarePaths.test(location.pathname) && !reduce && !sessionStorage.getItem('xvScared')) {
    setTimeout(function () {
      try { sessionStorage.setItem('xvScared', '1'); } catch (e) {}
      // 40% 概率触发一次，惊吓但不过度
      if (Math.random() < 0.4) window.XVScare();
    }, 2200 + Math.random() * 2600);
  }

  /* ---------- 附加惊吓/冲击：故障闪屏 / 低语闪现 / 血色氛围 / 渐晕 ---------- */
  function ensureEl(id) { var e = document.getElementById(id); if (!e) { e = document.createElement('div'); e.id = id; document.body.appendChild(e); } return e; }
  if (!reduce && cfg.haze) {
    ensureEl('xvBloodHaze').classList.add('on');
    ensureEl('xvVig');
  }
  window.XVGlitch = function () {
    if (!cfg.glitch || reduce) return;
    var g = ensureEl('xvGlitch'); g.classList.remove('show'); void g.offsetWidth; g.classList.add('show');
    setTimeout(function () { g.classList.remove('show'); }, 500);
  };
  var WHISPERS = ['别回头', '它在看你', '记录是唯一的收容', '你听见了吗', '帷幕之后', '有人在敲门', '第 13 层不存在', '它记住你了'];
  window.XVWhisper = function () {
    if (!cfg.whisper || reduce) return;
    var w = ensureEl('xvWhisper');
    w.textContent = WHISPERS[Math.floor(Math.random() * WHISPERS.length)];
    w.style.left = (8 + Math.random() * 60) + '%';
    w.style.top = (15 + Math.random() * 60) + '%';
    w.classList.remove('show'); void w.offsetWidth; w.classList.add('show');
    setTimeout(function () { w.classList.remove('show'); }, 1700);
  };
  // 叙事/探索页：低频随机氛围惊吓（与突脸错开）
  if (!reduce && scarePaths.test(location.pathname)) {
    setTimeout(function () {
      if (Math.random() < 0.55) window.XVWhisper();
    }, 5200 + Math.random() * 4000);
    setInterval(function () {
      if (Math.random() < 0.3) window.XVGlitch();
    }, 15000);
  }

  /* ---------- 设置面板 ---------- */
  function buildPanel() {
    var btn = document.createElement('div'); btn.id = 'xvFxBtn'; btn.title = '视觉特效设置'; btn.textContent = '✦'; document.body.appendChild(btn);
    var p = document.createElement('div'); p.id = 'xvFxPanel';
    var items = [['reveal', '滚动显现'], ['parallax', '视差动效'], ['magnetic', '磁吸按钮'], ['cursor', '光晕光标'], ['scare', '突脸惊吓'], ['glitch', '故障闪屏'], ['whisper', '低语闪现'], ['haze', '血色氛围']];
    p.innerHTML = '<h4>✦ 视觉特效 / FX</h4>' + items.map(function (it) {
      return '<div class="xv-fx-row"><b>' + it[1] + '</b><div class="xv-fx-sw' + (cfg[it[0]] ? ' on' : '') + '" data-fx="' + it[0] + '"></div></div>';
    }).join('') + '<div style="margin-top:10px;color:#666;font-size:10px">设置自动保存到本机</div>';
    document.body.appendChild(p);
    btn.onclick = function () { p.classList.toggle('open'); };
    p.querySelectorAll('.xv-fx-sw').forEach(function (sw) {
      sw.onclick = function () {
        var k = sw.getAttribute('data-fx'); cfg[k] = !cfg[k]; sw.classList.toggle('on', cfg[k]); save();
        if (k === 'cursor') location.reload();
        if (cfg[k]) {
          if (k === 'scare') window.XVScare();
          if (k === 'glitch') window.XVGlitch();
          if (k === 'whisper') window.XVWhisper();
          if (k === 'haze') ensureEl('xvBloodHaze').classList.add('on');
        } else if (k === 'haze') { var h = document.getElementById('xvBloodHaze'); if (h) h.classList.remove('on'); }
      };
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', buildPanel);
  else buildPanel();
})();
