/* 玄帷 · 声音引擎 v2：程序化合成的 BGM 循环 + 界面音效
   - 3 首无缝循环 BGM（帷幕 / 锻造 / 档案馆），按页面自动匹配，可手动切换
   - 10 个音效：click / hover / success / error / whoosh / glitch / heartbeat / unlock / type / door
   - 浏览器自动播放策略：首次用户交互后自动接管；音量与开关持久化
   - 公开 API：XVaudio.playSfx(name) / XVaudio.toggle() / XVaudio.setTrack(name) / XVaudio.on / XVaudio.sfxEnabled */
(function () {
  'use strict';
  var TRACKS = {
    veil: '/static/audio/bgm_veil.ogg',
    forge: '/static/audio/bgm_forge.ogg',
    archive: '/static/audio/bgm_archive.ogg'
  };
  var TRACK_NAMES = { veil: '帷幕 · 低频巨眼', forge: '锻造炉 · 铁与火', archive: '档案馆 · 雨与钟' };
  var SFX = {};
  ['click', 'hover', 'success', 'error', 'whoosh', 'glitch', 'heartbeat', 'unlock', 'type', 'door'].forEach(function (n) {
    SFX[n] = new Audio('/static/audio/sfx_' + n + '.ogg');
    SFX[n].preload = 'auto';
  });

  var store = { get: function (k, d) { try { var v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } }, set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
  var path = location.pathname;
  var defaultTrack = /^\/forge/.test(path) ? 'forge' : (/^\/(archive|entities|universe|lore|graph|timeline|daily|explore|search)/.test(path) ? 'archive' : 'veil');

  var state = {
    track: store.get('xv_bgm_track', defaultTrack) || defaultTrack,
    bgm: store.get('xv_bgm_on', '0') === '1',
    sfx: store.get('xv_sfx_on', '1') !== '0',
    vol: parseFloat(store.get('xv_bgm_vol', '0.55')) || 0.55,
    sfxVol: 0.55,
    armed: false
  };
  if (!TRACKS[state.track]) state.track = 'veil';

  var bgmEl = new Audio();
  bgmEl.loop = true; bgmEl.preload = 'auto'; bgmEl.src = TRACKS[state.track]; bgmEl.volume = 0;
  var targetVol = 0, fadeTimer = null;

  function fadeTo(v, ms) {
    targetVol = v;
    if (fadeTimer) clearInterval(fadeTimer);
    var steps = Math.max(1, Math.round(ms / 40)), i = 0, from = bgmEl.volume;
    fadeTimer = setInterval(function () {
      i++;
      bgmEl.volume = Math.max(0, Math.min(1, from + (targetVol - from) * (i / steps)));
      if (i >= steps) { clearInterval(fadeTimer); fadeTimer = null; }
    }, 40);
  }

  function startBgm() {
    if (!state.armed) return;
    if (bgmEl.src.indexOf(TRACKS[state.track]) === -1) bgmEl.src = TRACKS[state.track];
    var p = bgmEl.play();
    if (p && p.catch) p.catch(function () {});
    fadeTo(state.vol, 1400);
  }
  function stopBgm(ms) {
    fadeTo(0, ms || 700);
    setTimeout(function () { if (targetVol === 0) { try { bgmEl.pause(); } catch (e) {} } }, (ms || 700) + 60);
  }
  function arm() {
    if (state.armed) return;
    state.armed = true;
    if (state.bgm) startBgm();
    document.removeEventListener('pointerdown', arm);
    document.removeEventListener('keydown', arm);
  }
  document.addEventListener('pointerdown', arm, { passive: true });
  document.addEventListener('keydown', arm);

  function playSfx(name, vol) {
    if (!state.sfx) return;
    var a = SFX[name];
    if (!a) return;
    try {
      var node = a.cloneNode();
      node.volume = Math.min(1, (vol == null ? state.sfxVol : vol));
      var pr = node.play();
      if (pr && pr.catch) pr.catch(function () {});
    } catch (e) {}
  }

  function setTrack(name) {
    if (!TRACKS[name]) return;
    state.track = name; store.set('xv_bgm_track', name);
    var wasPlaying = state.bgm;
    bgmEl.src = TRACKS[name];
    if (wasPlaying) startBgm();
    syncUI();
  }

  function enableBgm(on) {
    state.bgm = !!on; store.set('xv_bgm_on', on ? '1' : '0');
    if (on) { arm(); if (state.armed) startBgm(); } else stopBgm();
    syncUI();
  }

  var dock = document.getElementById('audioDock');
  var btn = document.getElementById('audioToggle');
  var panel = document.getElementById('audioPanel');
  if (!dock) {
    dock = document.createElement('div'); dock.id = 'audioDock'; dock.className = 'audio-dock';
    btn = document.createElement('button'); btn.id = 'audioToggle'; btn.className = 'audio-toggle'; btn.textContent = '♪';
    panel = document.createElement('div'); panel.id = 'audioPanel'; panel.className = 'audio-panel';
    dock.appendChild(panel); dock.appendChild(btn); document.body.appendChild(dock);
  }
  if (!panel) {
    panel = document.createElement('div'); panel.id = 'audioPanel'; panel.className = 'audio-panel';
    dock.insertBefore(panel, btn);
  }
  panel.innerHTML =
    '<div class="ap-head">声音 / SOUND ENGINE</div>' +
    '<div class="ap-row"><span>BGM 背景乐</span><button class="ap-switch" id="apBgm">' + (state.bgm ? 'ON' : 'OFF') + '</button></div>' +
    '<div class="ap-row"><span>音效 SFX</span><button class="ap-switch" id="apSfx">' + (state.sfx ? 'ON' : 'OFF') + '</button></div>' +
    '<div class="ap-row ap-col"><span>曲目 <small id="apTrackName">' + (TRACK_NAMES[state.track] || '') + '</small></span>' +
    '<div class="ap-tracks">' +
    '<button data-track="veil">帷幕</button><button data-track="forge">锻造</button><button data-track="archive">档案</button>' +
    '</div></div>' +
    '<div class="ap-row ap-col"><span>音量 <small id="apVolVal">' + Math.round(state.vol * 100) + '%</small></span>' +
    '<input type="range" id="apVol" min="0" max="100" value="' + Math.round(state.vol * 100) + '"></div>' +
    '<div class="ap-foot">首次点击页面后生效 · 支持后台播放</div>';

  function syncUI() {
    if (btn) { btn.classList.toggle('on', state.bgm); }
    var b = document.getElementById('apBgm'); if (b) { b.textContent = state.bgm ? 'ON' : 'OFF'; b.classList.toggle('on', state.bgm); }
    var s = document.getElementById('apSfx'); if (s) { s.textContent = state.sfx ? 'ON' : 'OFF'; s.classList.toggle('on', state.sfx); }
    var tn = document.getElementById('apTrackName'); if (tn) tn.textContent = TRACK_NAMES[state.track] || '';
    panel.querySelectorAll('[data-track]').forEach(function (el) { el.classList.toggle('on', el.getAttribute('data-track') === state.track); });
    var v = document.getElementById('apVolVal'); if (v) v.textContent = Math.round(state.vol * 100) + '%';
  }
  syncUI();

  btn.addEventListener('click', function (e) {
    e.stopPropagation();
    arm();
    if (!state.bgm) enableBgm(true); else enableBgm(false);
    playSfx('click');
    panel.classList.toggle('open');
  });
  panel.addEventListener('click', function (e) { e.stopPropagation(); });
  document.addEventListener('click', function () { panel.classList.remove('open'); });
  document.getElementById('apBgm').addEventListener('click', function () { arm(); enableBgm(!state.bgm); playSfx('click'); });
  document.getElementById('apSfx').addEventListener('click', function () { state.sfx = !state.sfx; store.set('xv_sfx_on', state.sfx ? '1' : '0'); syncUI(); if (state.sfx) playSfx('click'); });
  panel.querySelectorAll('[data-track]').forEach(function (el) {
    el.addEventListener('click', function () { arm(); if (!state.bgm) enableBgm(true); setTrack(el.getAttribute('data-track')); playSfx('whoosh', 0.4); });
  });
  var vol = document.getElementById('apVol');
  vol.addEventListener('input', function () {
    state.vol = Math.min(1, Math.max(0, parseInt(vol.value, 10) / 100));
    store.set('xv_bgm_vol', String(state.vol));
    document.getElementById('apVolVal').textContent = Math.round(state.vol * 100) + '%';
    if (bgmEl.volume > 0.001) bgmEl.volume = state.vol;
  });

  /* 全局 UI 音效挂钩（事件委托，性能友好） */
  var hoverCd = 0;
  document.addEventListener('click', function (e) {
    var t = e.target.closest('button, .btn, .nav a, .nav-cta, .universe-card, .card-panel a');
    if (t && !t.closest('#audioDock')) playSfx('click', 0.35);
  }, true);
  document.addEventListener('mouseover', function (e) {
    var now = Date.now(); if (now - hoverCd < 90) return;
    var t = e.target.closest('.nav a, .btn, .universe-card, .subbar a');
    if (t) { hoverCd = now; playSfx('hover', 0.22); }
  });

  window.XVaudio = {
    playSfx: playSfx,
    toggle: function () { arm(); enableBgm(!state.bgm); },
    setTrack: setTrack,
    start: function () { state.bgm = true; store.set('xv_bgm_on', '1'); arm(); if (state.armed) startBgm(); syncUI(); },
    stop: function () { enableBgm(false); },
    get on() { return state.bgm; },
    get sfxEnabled() { return state.sfx; },
    sfx: playSfx
  };
})();
