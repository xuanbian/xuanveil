/* 玄帷 · 广告/公告位渲染（署名玄编）
 * 从 Supabase ads 表读取 active 推广位，在页面顶部横幅展示。
 * 可关闭（本机记忆），不遮挡、不阻塞。
 */
(function () {
  'use strict';
  if (window.__XV_ADS_LOADED) return;
  window.__XV_ADS_LOADED = true;
  function esc(s) { return window.XVEscape ? XVEscape(s) : String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function render(rows) {
    if (!rows || !rows.length) return;
    var host = document.getElementById('xvAdSlot');
    if (!host) return;
    // 只取 banner 位中权重最高的第一条
    var banner = rows.filter(function (a) { return a.active && (a.slot === 'banner' || !a.slot); })
      .sort(function (a, b) { return (b.weight || 0) - (a.weight || 0); })[0];
    if (!banner) return;
    try { if (sessionStorage.getItem('xvAdClosed_' + banner.id) === '1') return; } catch (e) {}
    var accent = /^#[0-9a-fA-F]{3,8}$/.test(banner.accent || '') ? banner.accent : '#b8272d';
    host.innerHTML =
      '<div class="xv-ad-inner" style="border-color:' + accent + '">' +
        '<span class="xv-ad-tag" style="background:' + accent + '">推广</span>' +
        '<div class="xv-ad-txt"><b>' + esc(banner.title) + '</b>' + (banner.subtitle ? '<span>' + esc(banner.subtitle) + '</span>' : '') + '</div>' +
        (banner.href ? '<a class="xv-ad-cta" style="color:' + accent + ';border-color:' + accent + '" href="' + esc(banner.href) + '">' + esc(banner.cta || '了解更多') + ' →</a>' : '') +
        '<button class="xv-ad-x" title="关闭">×</button>' +
      '</div>';
    host.style.display = 'block';
    host.querySelector('.xv-ad-x').onclick = function () {
      host.style.display = 'none';
      try { sessionStorage.setItem('xvAdClosed_' + banner.id, '1'); } catch (e) {}
    };
    try { XVTrack && XVTrack.event('ad_impression', banner.title); } catch (e) {}
  }

  function init() {
    var host = document.getElementById('xvAdSlot');
    if (!host) return;
    var C = window.XVCloud;
    if (!C || !C.available()) return;
    C.get('ads', 'select=*&active=eq.true&order=weight.desc&limit=20').then(render).catch(function () {});
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else setTimeout(init, 50);
})();
