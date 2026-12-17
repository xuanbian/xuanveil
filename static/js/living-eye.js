/* 玄帷 · 活体巨眼 — Canvas 程序化动态背景（视频降级方案，零加载成本） */
(function () {
  'use strict';
  var cv = document.getElementById('livingEye');
  if (!cv) return;
  var ctx = cv.getContext('2d');
  var W, H, cx, cy, t = 0, reduced = false;
  try { reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}

  var glyphs = ['玄','帷','收','容','记','录','罪','影','门','眼','契','约'];
  var motes = [];
  for (var i = 0; i < 26; i++) {
    motes.push({
      x: Math.random(), y: Math.random(),
      s: 8 + Math.random() * 20,
      sp: 0.0002 + Math.random() * 0.0006,
      a: 0.05 + Math.random() * 0.12,
      ph: Math.random() * 6.28
    });
  }

  function resize() {
    var r = cv.getBoundingClientRect();
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = cv.width = r.width * dpr;
    H = cv.height = r.height * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    W = r.width; H = r.height;
    cx = W * 0.5; cy = H * 0.5;
  }
  window.addEventListener('resize', resize);
  resize();

  // 心跳包络：双峰
  function heartbeat(tt) {
    var p = (tt % 3.2) / 3.2;
    var b1 = Math.exp(-Math.pow((p - 0.08) / 0.05, 2));
    var b2 = 0.6 * Math.exp(-Math.pow((p - 0.24) / 0.07, 2));
    return b1 + b2;
  }

  function draw() {
    if (!reduced) t += 0.016;
    ctx.clearRect(0, 0, W, H);

    // 漂浮符文
    ctx.font = '16px "Noto Serif CJK SC", serif';
    ctx.textAlign = 'center';
    motes.forEach(function (m, i) {
      m.y -= m.sp;
      if (m.y < -0.05) { m.y = 1.05; m.x = Math.random(); }
      var gx = m.x * W + Math.sin(t * 0.5 + m.ph) * 12;
      var gy = m.y * H;
      var alpha = m.a * (0.6 + 0.4 * Math.sin(t + m.ph));
      ctx.fillStyle = 'rgba(229,52,61,' + alpha + ')';
      ctx.font = m.s + 'px "Noto Serif CJK SC", serif';
      ctx.fillText(glyphs[i % glyphs.length], gx, gy);
    });

    // 巨眼光晕（心跳脉动）
    var hb = heartbeat(t);
    var glowR = Math.min(W, H) * (0.20 + hb * 0.03);
    var grad = ctx.createRadialGradient(cx, cy, glowR * 0.1, cx, cy, glowR * 1.8);
    grad.addColorStop(0, 'rgba(200,20,28,' + (0.16 + hb * 0.14) + ')');
    grad.addColorStop(0.4, 'rgba(140,12,18,' + (0.08 + hb * 0.08) + ')');
    grad.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, W, H);

    // 眼形（杏仁）
    var ew = Math.min(W * 0.30, 320) * (1 + hb * 0.02);
    var eh = ew * 0.42;
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(cx - ew, cy);
    ctx.quadraticCurveTo(cx, cy - eh, cx + ew, cy);
    ctx.quadraticCurveTo(cx, cy + eh, cx - ew, cy);
    ctx.closePath();
    ctx.clip();

    // 眼白（暗红）
    var sg = ctx.createLinearGradient(cx - ew, cy - eh, cx + ew, cy + eh);
    sg.addColorStop(0, '#1a0507');
    sg.addColorStop(0.5, '#3a080c');
    sg.addColorStop(1, '#120305');
    ctx.fillStyle = sg;
    ctx.fillRect(cx - ew, cy - eh, ew * 2, eh * 2);

    // 虹膜
    var irisR = eh * (0.92 + hb * 0.06);
    var ig = ctx.createRadialGradient(cx, cy, irisR * 0.2, cx, cy, irisR);
    ig.addColorStop(0, '#ff3b30');
    ig.addColorStop(0.3, '#c0181f');
    ig.addColorStop(0.7, '#5a080d');
    ig.addColorStop(1, '#1a0204');
    ctx.fillStyle = ig;
    ctx.beginPath(); ctx.arc(cx, cy, irisR, 0, 6.283); ctx.fill();

    // 虹膜放射纹（缓慢旋转）
    ctx.save();
    ctx.translate(cx, cy); ctx.rotate(t * 0.06);
    for (var k = 0; k < 24; k++) {
      ctx.rotate(6.283 / 24);
      ctx.strokeStyle = 'rgba(0,0,0,' + (0.15 + 0.1 * Math.sin(k + t)) + ')';
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(irisR * 0.28, 0); ctx.lineTo(irisR * 0.92, 0); ctx.stroke();
    }
    ctx.restore();

    // 瞳孔（收缩/放大）
    var pupilR = irisR * (0.30 + 0.06 * Math.sin(t * 1.3));
    ctx.fillStyle = '#050101';
    ctx.beginPath(); ctx.arc(cx, cy, pupilR, 0, 6.283); ctx.fill();
    // 瞳孔高光
    ctx.fillStyle = 'rgba(255,120,120,K)'.replace('K', (0.5 + hb * 0.4).toFixed(2));
    ctx.beginPath(); ctx.arc(cx - pupilR * 0.3, cy - pupilR * 0.3, pupilR * 0.18, 0, 6.283); ctx.fill();

    ctx.restore();

    // 眼轮廓
    ctx.strokeStyle = 'rgba(184,39,45,' + (0.5 + hb * 0.3) + ')';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(cx - ew, cy);
    ctx.quadraticCurveTo(cx, cy - eh, cx + ew, cy);
    ctx.quadraticCurveTo(cx, cy + eh, cx - ew, cy);
    ctx.stroke();

    // 偶发故障闪烁
    if (Math.random() < 0.012) {
      ctx.fillStyle = 'rgba(229,52,61,0.06)';
      var fy = Math.random() * H;
      ctx.fillRect(0, fy, W, 2 + Math.random() * 8);
    }

    requestAnimationFrame(draw);
  }
  draw();
})();
