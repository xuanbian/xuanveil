/* 玄帷 · 广告/公告位渲染（署名玄编）
 * 优先从 Supabase ads 表读取 active 推广位；云端不可达时用内置推广位兜底，
 * 保证任何环境都能展示（含离线）。支持 banner 顶部横幅 + 多处 inline 卡片位。
 * 可关闭（本机记忆），不遮挡、不阻塞。所有外链与颜色经安全校验，杜绝注入。
 */
(function () {
  'use strict';
  if (window.__XV_ADS_LOADED) return;
  window.__XV_ADS_LOADED = true;
  function esc(s) { return window.XVEscape ? XVEscape(s) : String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]; }); }
  function safeColor(v, d) { return window.XVSafeColor ? XVSafeColor(v, d) : (/^#[0-9a-fA-F]{3,8}$/.test(v || '') ? v : d); }
  function safeHref(v) { return window.XVSafeHref ? XVSafeHref(v) : '#'; }

  // 内置推广位（离线兜底 / 搜索引擎推广落地）：全部站内相对链接，安全可控
  var FALLBACK = [
    { id: 'f1', slot: 'banner', title: '加入玄帷编纂部', subtitle: '你的档案，值得被全世界看见 · 免费注册', cta: '立即加入', href: '/register', accent: '#b8272d', weight: 10 },
    { id: 'f2', slot: 'banner', title: '开放广场已上线', subtitle: '像社交网络一样发帖、点赞、评论、关注', cta: '进入广场', href: '/square', accent: '#8b5cf6', weight: 9 },
    { id: 'f3', slot: 'banner', title: '游戏厅全面升级', subtitle: '三十款原创游戏，成绩跨设备同步排行榜', cta: '去游戏厅', href: '/arcade', accent: '#d4a017', weight: 8 },
    { id: 'f4', slot: 'banner', title: 'AI 档案锻造台', subtitle: '输入主题，让编纂官为你生成一份异常档案', cta: '开始锻造', href: '/forge', accent: '#2e8b7a', weight: 7 },
    { id: 'f5', slot: 'banner', title: '夜班宇宙 · 十八段互动叙事', subtitle: '灯塔、急诊、深海、午夜图书馆、停摆钟楼……你敢值第几个夜班？', cta: '进入夜班', href: '/nights', accent: '#5b8db8', weight: 6 },
    { id: 'f6', slot: 'banner', title: '影像长廊', subtitle: '来自「另一侧」的真实影像记录', cta: '观看影像', href: '/gallery', accent: '#c2185b', weight: 5 },
    { id: 'f7', slot: 'banner', title: '三十款原创小游戏', subtitle: '反应/记忆/心算/策略/推理，成绩跨设备同步', cta: '挑战排行榜', href: '/arcade', accent: '#e07b39', weight: 9 },
    { id: 'f8', slot: 'banner', title: 'AI 对辩庭', subtitle: '让两个 AI 就异常档案展开辩论，你来做裁判', cta: '进入对辩', href: '/duel', accent: '#7b5cd6', weight: 8 },
    { id: 'f9', slot: 'banner', title: '收容判定局', subtitle: '上传线索，让 AI 为你鉴定异常等级', cta: '开始鉴定', href: '/identify', accent: '#2e8b7a', weight: 8 },
    { id: 'f10', slot: 'banner', title: '开放广场', subtitle: '发布你的异常档案，与万名编纂官共建世界观', cta: '去广场', href: '/square', accent: '#b8272d', weight: 7 },
    { id: 'f11', slot: 'banner', title: '推广中心', subtitle: '为玄帷打广告？领取关键词包与文案素材', cta: '查看推广', href: '/promote', accent: '#4a7c59', weight: 6 },
    { id: 'f12', slot: 'banner', title: '观测台', subtitle: '实时查看全站访问与互动数据', cta: '进入观测', href: '/admin', accent: '#d4a017', weight: 5 },
    { id: 'f13', slot: 'banner', title: '原创世界观圣经', subtitle: '玄书界域、收容分级、异常档案完整设定', cta: '探索世界观', href: '/universe', accent: '#8b5cf6', weight: 7 },
    { id: 'f14', slot: 'banner', title: 'AI 互动叙事', subtitle: '与编纂官共创属于你的异常故事', cta: '开始共创', href: '/story', accent: '#2e8b7a', weight: 7 },
    { id: 'f15', slot: 'banner', title: 'AI 实时对战', subtitle: '档案盲猜、限时辩论，与玩家实时过招', cta: '进入竞技场', href: '/arena', accent: '#b8272d', weight: 6 },
    { id: 'f16', slot: 'banner', title: '档案对比器', subtitle: '并排比对两份异常档案的异同', cta: '开始对比', href: '/compare', accent: '#5b8db8', weight: 5 },
    { id: 'f17', slot: 'banner', title: '编年时间线', subtitle: '梳理玄书世界的关键事件与因果', cta: '查看年表', href: '/timeline', accent: '#d4a017', weight: 5 },
    { id: 'f18', slot: 'banner', title: '徽章成就', subtitle: '探索、创作、竞技，解锁你的编纂官徽章', cta: '查看徽章', href: '/badges', accent: '#4a7c59', weight: 6 },
    { id: 'f19', slot: 'banner', title: '知识图谱', subtitle: '可视化浏览档案之间的关联网络', cta: '打开图谱', href: '/graph', accent: '#7b5cd6', weight: 5 },
    { id: 'f20', slot: 'banner', title: '每日档案', subtitle: '每天一份精选异常，日日更新', cta: '读今日档案', href: '/daily', accent: '#c2185b', weight: 6 }
  ];

  function bannerHtml(a) {
    var accent = safeColor(a.accent, '#b8272d');
    var href = safeHref(a.href);
    return '<div class="xv-ad-inner" style="border-color:' + accent + '">' +
      '<span class="xv-ad-tag" style="background:' + accent + '">' + esc(a.tag || '推广') + '</span>' +
      '<div class="xv-ad-txt"><b>' + esc(a.title) + '</b>' + (a.subtitle ? '<span>' + esc(a.subtitle) + '</span>' : '') + '</div>' +
      (a.href ? '<a class="xv-ad-cta" style="color:' + accent + ';border-color:' + accent + '" href="' + esc(href) + '" rel="noopener noreferrer nofollow">' + esc(a.cta || '了解更多') + ' →</a>' : '') +
      '<button class="xv-ad-x" title="关闭" aria-label="关闭推广">×</button>' +
    '</div>';
  }

  function bindClose(host, id) {
    var x = host.querySelector('.xv-ad-x');
    if (x) x.onclick = function () {
      host.style.display = 'none';
      try { sessionStorage.setItem('xvAdClosed_' + id, '1'); } catch (e) {}
    };
  }

  function renderBanner(rows) {
    var host = document.getElementById('xvAdSlot');
    if (!host) return;
    var pool = (rows && rows.length ? rows : FALLBACK).filter(function (a) {
      return a.active !== false && (a.slot === 'banner' || !a.slot);
    }).sort(function (a, b) { return (b.weight || 0) - (a.weight || 0); });
    if (!pool.length) return;
    // 轮播：按访问序号取模，避免每次都是同一条
    var idx = 0;
    try { var n = parseInt(sessionStorage.getItem('xvAdCycle') || '0', 10); idx = (isNaN(n) ? 0 : n) % pool.length; sessionStorage.setItem('xvAdCycle', String(n + 1 || 1)); } catch (e) { idx = Math.floor(Math.random() * pool.length); }
    var banner = pool[idx % pool.length];
    try { if (sessionStorage.getItem('xvAdClosed_' + banner.id) === '1') return; } catch (e) {}
    host.innerHTML = bannerHtml(banner);
    host.style.display = 'block';
    bindClose(host, banner.id);
    try { XVTrack && XVTrack.event('ad_impression', banner.title); } catch (e) {}
  }

  function renderInline(rows) {
    var hosts = document.querySelectorAll('[data-xv-ad]');
    if (!hosts.length) return;
    var pool = (rows && rows.length ? rows : FALLBACK).filter(function (a) { return a.active !== false; });
    if (!pool.length) return;
    Array.prototype.forEach.call(hosts, function (host, i) {
      var a = pool[i % pool.length];
      host.innerHTML = bannerHtml(a);
      host.classList.add('xv-ad-inline');
      bindClose(host, 'inline_' + i + '_' + a.id);
    });
  }

  function render(rows) {
    renderBanner(rows);
    renderInline(rows);
  }

  function init() {
    var C = window.XVCloud;
    if (C && C.available()) {
      C.get('ads', 'select=*&active=eq.true&order=weight.desc&limit=30')
        .then(function (rows) { render(rows && rows.length ? rows : FALLBACK); })
        .catch(function () { render(FALLBACK); });
    } else {
      render(FALLBACK);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else setTimeout(init, 50);
})();
