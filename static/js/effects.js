/* 玄帷 · 视觉特效层：光标光晕 / 滚动显现 / 卡片微倾斜 / 页面入场 / 回到顶部
   全部尊重 prefers-reduced-motion，低性能设备自动降级。作者：玄编 */
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia && window.matchMedia('(pointer: fine)').matches;

  /* 页面入场 */
  document.documentElement.classList.add('xv-enter');
  setTimeout(function () { document.documentElement.classList.remove('xv-enter'); }, 620);

  if (!reduce) {
    /* 光标光晕 */
    if (fine) {
      var glow = document.createElement('div'); glow.className = 'xv-cursor-glow'; document.body.appendChild(glow);
      var dot = document.createElement('div'); dot.className = 'xv-cursor-dot'; document.body.appendChild(dot);
      var tx = innerWidth / 2, ty = innerHeight / 2, cx = tx, cy = ty;
      document.addEventListener('mousemove', function (e) { tx = e.clientX; ty = e.clientY; dot.style.transform = 'translate(' + tx + 'px,' + ty + 'px)'; }, { passive: true });
      (function tick() {
        cx += (tx - cx) * 0.12; cy += (ty - cy) * 0.12;
        glow.style.transform = 'translate(' + cx.toFixed(1) + 'px,' + cy.toFixed(1) + 'px)';
        requestAnimationFrame(tick);
      })();
    }

    /* 滚动显现（对未标记 .reveal 的卡片与标题统一增量） */
    if ('IntersectionObserver' in window) {
      var sel = 'section > .wrap > .reveal, .universe-card, .card-panel, .dash-card, .chart-box, .img-strip img, .lesson, .game-card';
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) { en.target.classList.add('xv-in'); io.unobserve(en.target); }
        });
      }, { threshold: 0.08, rootMargin: '0px 0px -40px 0px' });
      document.querySelectorAll(sel).forEach(function (el) {
        if (el.classList.contains('reveal')) return; /* 已有 main.js 处理 */
        el.classList.add('xv-reveal'); io.observe(el);
      });
    }

    /* 卡片微倾斜 */
    if (fine) {
      document.querySelectorAll('.universe-card').forEach(function (card) {
        var raf = null;
        card.addEventListener('mousemove', function (e) {
          if (raf) return;
          raf = requestAnimationFrame(function () {
            raf = null;
            var r = card.getBoundingClientRect();
            var rx = ((e.clientY - r.top) / r.height - 0.5) * -5;
            var ry = ((e.clientX - r.left) / r.width - 0.5) * 6;
            card.style.transform = 'perspective(800px) rotateX(' + rx.toFixed(2) + 'deg) rotateY(' + ry.toFixed(2) + 'deg) translateY(-3px)';
          });
        });
        card.addEventListener('mouseleave', function () { card.style.transform = ''; });
      });
    }
  }

  /* 回到顶部 */
  var top = document.createElement('button');
  top.className = 'xv-top'; top.type = 'button'; top.title = '回到顶部'; top.innerHTML = '↑';
  top.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }); if (window.XVaudio) XVaudio.playSfx('whoosh', 0.25); });
  document.body.appendChild(top);
  var onScroll = function () { top.classList.toggle('show', window.scrollY > 600); };
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
})();
