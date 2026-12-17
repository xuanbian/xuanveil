/* 玄帷 · 程序化视觉引擎 XVVisual （署名玄编）
   无需外部图片：根据种子生成独特的动态 SVG 场景插画，可嵌入任意页面。
   提供：scene(seed,type) 生成场景插画、portrait(seed) 生成档案肖像、ambient(el) 粒子氛围。 */
(function () {
  'use strict';
  function hash(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return Math.abs(h); }
  function rnd(seed) { var s = hash(String(seed)); return function () { s = (s * 9301 + 49297) % 233280; return s / 233280; }; }

  var PALETTES = [
    ['#0a0a0c', '#b8272d', '#e5646d', '#4a1013'],
    ['#071014', '#1f6f78', '#5fd0d8', '#0d3b42'],
    ['#100c08', '#b08d3f', '#e8c877', '#4a3a17'],
    ['#0c0a12', '#6b4a9e', '#b08ce8', '#2f1f4a'],
    ['#080c0a', '#3f8f5f', '#79d9a0', '#1a3d28'],
    ['#100808', '#8f3f4f', '#e07a90', '#3d1a24']
  ];

  // 场景插画：根据 seed 与类型生成动态 SVG
  function scene(seed, type) {
    var r = rnd(seed), pal = PALETTES[Math.floor(r() * PALETTES.length)];
    var bg = pal[0], main = pal[1], glow = pal[2], deep = pal[3];
    var W = 800, H = 450, id = 'v' + hash(seed + type).toString(36);
    var parts = [];

    // 天空渐变 + 光晕
    parts.push('<defs><radialGradient id="g' + id + '" cx="' + (30 + r() * 40) + '%" cy="28%" r="60%">' +
      '<stop offset="0%" stop-color="' + glow + '" stop-opacity=".35"/><stop offset="60%" stop-color="' + main + '" stop-opacity=".08"/><stop offset="100%" stop-color="' + bg + '" stop-opacity="0"/></radialGradient>' +
      '<linearGradient id="s' + id + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="' + deep + '"/><stop offset="100%" stop-color="' + bg + '"/></linearGradient>' +
      '<filter id="b' + id + '"><feGaussianBlur stdDeviation="12"/></filter></defs>');
    parts.push('<rect width="' + W + '" height="' + H + '" fill="url(#s' + id + ')"/>');
    parts.push('<rect width="' + W + '" height="' + H + '" fill="url(#g' + id + ')"/>');

    // 星点/尘
    for (var i = 0; i < 40; i++) {
      var sx = r() * W, sy = r() * H * 0.7, sr = r() * 1.6 + 0.3;
      parts.push('<circle cx="' + sx.toFixed(0) + '" cy="' + sy.toFixed(0) + '" r="' + sr.toFixed(1) + '" fill="' + glow + '" opacity="' + (0.15 + r() * 0.5).toFixed(2) + '"><animate attributeName="opacity" values="' + (0.1 + r() * 0.3).toFixed(2) + ';0.8;' + (0.1 + r() * 0.2).toFixed(2) + '" dur="' + (2 + r() * 4).toFixed(1) + 's" repeatCount="indefinite"/></circle>');
    }

    // 圆月/光眼
    var mx = 200 + r() * 400, my = 100 + r() * 80, mr = 40 + r() * 40;
    parts.push('<circle cx="' + mx.toFixed(0) + '" cy="' + my.toFixed(0) + '" r="' + mr.toFixed(0) + '" fill="' + glow + '" opacity=".12" filter="url(#b' + id + ')"/>');
    parts.push('<circle cx="' + mx.toFixed(0) + '" cy="' + my.toFixed(0) + '" r="' + (mr * 0.6).toFixed(0) + '" fill="' + glow + '" opacity=".5"/>');
    parts.push('<circle cx="' + mx.toFixed(0) + '" cy="' + my.toFixed(0) + '" r="' + (mr * 0.28).toFixed(0) + '" fill="' + bg + '" opacity=".85"/>');

    // 主题剪影
    if (type === 'tower' || /灯塔|哨所|塔/.test(seed)) {
      var tx = W * (0.35 + r() * 0.3);
      parts.push('<path d="M' + (tx - 26) + ' ' + H + ' L' + (tx - 12) + ' 150 L' + (tx + 12) + ' 150 L' + (tx + 26) + ' ' + H + 'Z" fill="' + bg + '" stroke="' + main + '" stroke-width="1.5"/>');
      parts.push('<rect x="' + (tx - 18) + '" y="120" width="36" height="34" fill="' + deep + '" stroke="' + main + '" stroke-width="1.5"/>');
      parts.push('<path d="M' + (tx - 22) + ' 120 L' + tx + ' 96 L' + (tx + 22) + ' 120Z" fill="' + bg + '" stroke="' + main + '" stroke-width="1.5"/>');
      // 旋转光束
      parts.push('<g style="transform-origin:' + tx + 'px 138px;animation:xvbeam 6s linear infinite"><path d="M' + tx + ' 138 L' + (tx - 300) + ' 60 L' + (tx - 300) + ' 216Z" fill="' + glow + '" opacity=".10"/></g>');
    } else if (type === 'city' || /医院|地铁|宿舍|楼|城/.test(seed)) {
      for (var b = 0; b < 9; b++) {
        var bx = b * 92 + r() * 30, bw = 60 + r() * 40, bh = 120 + r() * 220;
        parts.push('<rect x="' + bx + '" y="' + (H - bh) + '" width="' + bw + '" height="' + bh + '" fill="' + bg + '" stroke="' + main + '" stroke-width="1" opacity=".9"/>');
        for (var w = 0; w < 6; w++) {
          var wy = H - bh + 16 + w * 32;
          if (wy < H - 10 && r() > 0.4) parts.push('<rect x="' + (bx + 10 + (w % 2) * 20) + '" y="' + wy + '" width="8" height="12" fill="' + (r() > 0.5 ? glow : main) + '" opacity="' + (0.3 + r() * 0.5).toFixed(2) + '"><animate attributeName="opacity" values=".2;0.9;.2" dur="' + (3 + r() * 5).toFixed(1) + 's" repeatCount="indefinite"/></rect>');
        }
      }
    } else if (type === 'mountain' || /雪|山|雪线/.test(seed)) {
      parts.push('<path d="M0 ' + H + ' L' + (W * 0.25) + ' 180 L' + (W * 0.45) + ' 300 L' + (W * 0.62) + ' 140 L' + (W * 0.85) + ' 320 L' + W + ' 220 L' + W + ' ' + H + 'Z" fill="' + deep + '" stroke="' + main + '" stroke-width="1.5"/>');
      parts.push('<path d="M' + (W * 0.62) + ' 140 L' + (W * 0.56) + ' 190 L' + (W * 0.62) + ' 175 L' + (W * 0.68) + ' 195Z" fill="' + glow + '" opacity=".4"/>');
    } else {
      // 默认：档案/眼睛主题 —— 层叠网格 + 中央眼
      for (var g = 0; g < 6; g++) {
        var gy = H - 40 - g * 22;
        parts.push('<path d="M0 ' + gy + ' Q' + (W / 2) + ' ' + (gy - 30) + ' ' + W + ' ' + gy + '" fill="none" stroke="' + main + '" stroke-width="1" opacity="' + (0.08 + g * 0.03).toFixed(2) + '"/>');
      }
      var ex = W / 2, ey = H * 0.42;
      parts.push('<ellipse cx="' + ex + '" cy="' + ey + '" rx="150" ry="70" fill="' + bg + '" stroke="' + main + '" stroke-width="2" opacity=".9"/>');
      parts.push('<circle cx="' + ex + '" cy="' + ey + '" r="52" fill="' + glow + '" opacity=".6"><animate attributeName="r" values="48;58;48" dur="4s" repeatCount="indefinite"/></circle>');
      parts.push('<circle cx="' + ex + '" cy="' + ey + '" r="24" fill="' + bg + '"/>');
      parts.push('<circle cx="' + (ex + 8) + '" cy="' + (ey - 8) + '" r="6" fill="' + glow + '"/>');
    }

    // 前景雾
    parts.push('<path d="M0 ' + H + ' Q' + (W / 3) + ' ' + (H - 60) + ' ' + (W * 0.66) + ' ' + H + ' T' + W + ' ' + H + ' L' + W + ' ' + H + ' L0 ' + H + 'Z" fill="' + bg + '" opacity=".7"/>');

    return '<svg viewBox="0 0 ' + W + ' ' + H + '" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid slice" style="width:100%;height:100%;display:block">' + parts.join('') + '</svg>';
  }

  // 档案肖像：几何抽象头像
  function portrait(seed) {
    var r = rnd(seed), pal = PALETTES[Math.floor(r() * PALETTES.length)];
    var id = 'p' + hash(seed).toString(36);
    var skin = pal[3], line = pal[1], accent = pal[2];
    var shape = r() > 0.5 ? 'M20 100 Q20 30 60 30 Q100 30 100 100' : 'M15 100 L30 35 L90 35 L105 100';
    return '<svg viewBox="0 0 120 110" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%">' +
      '<defs><linearGradient id="' + id + '" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="' + pal[0] + '"/><stop offset="1" stop-color="' + skin + '"/></linearGradient></defs>' +
      '<rect width="120" height="110" fill="url(#' + id + ')"/>' +
      '<path d="' + shape + ' L100 110 L20 110Z" fill="' + skin + '" stroke="' + line + '" stroke-width="2"/>' +
      '<circle cx="45" cy="62" r="4" fill="' + accent + '"><animate attributeName="opacity" values="1;.2;1" dur="' + (2 + r() * 3).toFixed(1) + 's" repeatCount="indefinite"/></circle>' +
      '<circle cx="75" cy="62" r="4" fill="' + accent + '"><animate attributeName="opacity" values="1;.2;1" dur="' + (2 + r() * 3).toFixed(1) + 's" repeatCount="indefinite"/></circle>' +
      '<path d="M50 85 Q60 ' + (r() > 0.5 ? '92' : '80') + ' 70 85" fill="none" stroke="' + line + '" stroke-width="1.5"/>' +
      '</svg>';
  }

  // 粒子氛围：在容器内注入漂浮粒子
  function ambient(el) {
    if (!el) return;
    var r = rnd(el.id || 'xv'), frag = document.createDocumentFragment();
    for (var i = 0; i < 18; i++) {
      var p = document.createElement('i');
      var sz = (2 + r() * 4);
      p.style.cssText = 'position:absolute;width:' + sz + 'px;height:' + sz + 'px;background:' + PALETTES[0][2] + ';border-radius:50%;left:' + (r() * 100) + '%;top:' + (r() * 100) + '%;opacity:' + (0.1 + r() * 0.4) + ';pointer-events:none;animation:xvfloat ' + (6 + r() * 10) + 's linear infinite;animation-delay:-' + (r() * 10) + 's';
      frag.appendChild(p);
    }
    if (!document.getElementById('xvVisualStyle')) {
      var st = document.createElement('style'); st.id = 'xvVisualStyle';
      st.textContent = '@keyframes xvfloat{0%{transform:translate(0,0)}50%{transform:translate(20px,-30px)}100%{transform:translate(0,0)}}' +
        '@keyframes xvbeam{to{transform:rotate(360deg)}}';
      document.head.appendChild(st);
    }
    el.style.position = el.style.position || 'relative'; el.style.overflow = 'hidden';
    el.appendChild(frag);
  }

  // 自动注入：为标记 data-xv-scene 的元素生成插画
  function auto() {
    document.querySelectorAll('[data-xv-scene]').forEach(function (el) {
      var seed = el.getAttribute('data-xv-scene'), type = el.getAttribute('data-xv-type') || '';
      if (el.dataset.xvDone) return; el.dataset.xvDone = '1';
      el.innerHTML = scene(seed, type);
    });
    document.querySelectorAll('[data-xv-portrait]').forEach(function (el) {
      if (el.dataset.xvDone) return; el.dataset.xvDone = '1';
      el.innerHTML = portrait(el.getAttribute('data-xv-portrait'));
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', auto); else auto();

  window.XVVisual = { scene: scene, portrait: portrait, ambient: ambient, auto: auto, PALETTES: PALETTES };
})();
