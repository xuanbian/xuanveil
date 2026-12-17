/* 玄帷 · 新手引导（首次访问自动触发，可随时从右下角「?」或按 ? 键重播）
   作者署名：玄编 */
(function () {
  'use strict';
  var STEPS = [
    { sel: '.brand', title: '欢迎来到玄帷', text: '这里是原创多宇宙异常档案开放平台。三界五层，帷幕相隔——记录，是唯一的收容。' },
    { sel: '.nav a[href="/archive"]', title: '① 读档案', text: '25+ 份核心异常档案，双语呈现、分级、收容程序与事故记录，全部可搜索、可评论、可收藏。' },
    { sel: '.nav a[href="/forge"]', title: '② AI 锻造炉', text: '输入一个念头，智谱 GLM 会流式为你显形一份新档案；1 秒出字，AI 拥堵时自动切换离线编纂引擎，永不失败。生成后可一键发布到社群。' },
    { sel: '.nav a[href="/game"]', title: '③ 夜班游戏', text: '《收容失效 · 夜班》：六个结局的互动叙事。理智、道具、时间都在你手里——今晚三点三十三分，别照镜子。' },
    { sel: '.nav a[href="/submit"]', title: '④ 写下你的档案', text: '任何人都能投稿。通过审核即进入社群档案库，优秀作品会升格为官方档案，并同步写入 Supabase 云端。' },
    { sel: '#audioToggle', title: '⑤ 声音引擎', text: '点这里开启 BGM 与音效：三首程序化合成的无缝循环曲目、十种界面音效，可切换曲目与音量。建议戴耳机。' },
    { sel: '.footer-bottom', title: '⑥ 署名与致谢', text: '玄帷由玄编创立并开发。完整创建者、技术栈与开源致谢见「关于」与「致谢名单」。祝你在帷幕另一侧玩得愉快。' }
  ];
  var idx = 0, root = null, box = null, card = null, active = false, prevFocus = null;

  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) {} return null; }

  function ensureRoot() {
    if (root) return;
    root = document.getElementById('tourRoot') || document.body.appendChild(Object.assign(document.createElement('div'), { id: 'tourRoot' }));
    box = document.createElement('div'); box.className = 'tour-box';
    card = document.createElement('div'); card.className = 'tour-card';
    root.appendChild(box); root.appendChild(card);
  }

  function visible(el) {
    if (!el) return false;
    var r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) return false;
    var s = getComputedStyle(el);
    return s.visibility !== 'hidden' && s.display !== 'none';
  }

  function findStep(i) {
    while (i < STEPS.length) {
      var el = document.querySelector(STEPS[i].sel);
      if (visible(el)) return { el: el, step: STEPS[i], i: i };
      i++;
    }
    return null;
  }

  /* 仅做遮罩与卡片的视觉定位，绝不触发滚动。
     （旧版本在这里调用 scrollIntoView，与 scroll 监听形成无限回环，
       导致页面被反复拽回顶部、无法使用。已彻底移除。） */
  function position() {
    if (!active) return;
    var cur = findStep(idx);
    if (!cur) { end(true); return; }
    idx = cur.i;
    var r = cur.el.getBoundingClientRect();
    var pad = 8;
    box.style.left = (r.left - pad) + 'px';
    box.style.top = (r.top - pad) + 'px';
    box.style.width = (r.width + pad * 2) + 'px';
    box.style.height = (r.height + pad * 2) + 'px';
    /* 卡片定位 */
    var cw = 340, ch = 190;
    var vw = window.innerWidth, vh = window.innerHeight;
    var left = Math.min(Math.max(14, r.left), vw - cw - 14);
    var top = r.bottom + 16;
    if (top + ch > vh - 10) top = Math.max(10, r.top - ch - 16);
    card.style.left = left + 'px'; card.style.top = top + 'px';
    var total = STEPS.length;
    card.innerHTML =
      '<div class="tour-progress">新手引导 · ' + (idx + 1) + ' / ' + total + '</div>' +
      '<div class="tour-title">' + cur.step.title + '</div>' +
      '<div class="tour-text">' + cur.step.text + '</div>' +
      '<div class="tour-actions">' +
      '<button class="tour-skip" data-act="skip">跳过</button>' +
      '<span style="flex:1"></span>' +
      (idx > 0 ? '<button class="tour-prev" data-act="prev">上一步</button>' : '') +
      '<button class="tour-next" data-act="next">' + (idx === total - 1 ? '开始探索 →' : '下一步 →') + '</button>' +
      '</div>';
    card.querySelectorAll('[data-act]').forEach(function (b) {
      b.addEventListener('click', function (e) {
        e.stopPropagation();
        var a = b.getAttribute('data-act');
        if (window.XVaudio) XVaudio.playSfx('click', 0.4);
        if (a === 'next') { idx++; startAt(idx); }
        else if (a === 'prev') { idx = Math.max(0, idx - 1); startAt(idx); }
        else end(true);
      });
    });
  }

  /* 仅在「切换步骤」时把目标滚入视野一次；带节流锁，且用 block:'nearest'
     避免过度滚动。scroll 监听器只会调用 position()，不会调用这里，因此不会回环。 */
  var revealTimer = null;
  function revealOnce(cur) {
    if (!cur || !cur.el) return;
    if (revealTimer) clearTimeout(revealTimer);
    revealTimer = setTimeout(function () {
      revealTimer = null;
      if (!active) return;
      var r = cur.el.getBoundingClientRect();
      var pad = 24;
      if (r.top < pad || r.bottom > window.innerHeight - pad) {
        try { cur.el.scrollIntoView({ behavior: 'instant', block: 'center' }); } catch (e) {}
      }
    }, 60);
  }

  function startAt(i) {
    ensureRoot();
    idx = i;
    var cur = findStep(idx);
    if (!cur) { end(true); return; }
    idx = cur.i;
    active = true;
    root.classList.add('active');
    document.body.classList.add('tour-on');
    card.style.display = 'block'; box.style.display = 'block';
    if (i === 0) card.style.animation = 'tourIn .35s';
    position();
    revealOnce(cur);
  }

  function end(done) {
    active = false;
    if (root) root.classList.remove('active');
    if (box) box.style.display = 'none';
    if (card) card.style.display = 'none';
    document.body.classList.remove('tour-on');
    if (done) store('xv_tour_done', '1');
    if (revealTimer) { clearTimeout(revealTimer); revealTimer = null; }
    if (scrollTimer) { clearTimeout(scrollTimer); scrollTimer = null; }
    window.removeEventListener('resize', position);
    window.removeEventListener('scroll', onScroll, true);
  }

  var scrollTimer = null;
  function onScroll() {
    if (!active) return;
    if (scrollTimer) clearTimeout(scrollTimer);
    scrollTimer = setTimeout(position, 80);
  }

  window.XVStartTour = function (force) {
    if (active) return;
    ensureRoot();
    window.addEventListener('resize', position);
    window.addEventListener('scroll', onScroll, true);
    startAt(0);
    if (window.XVaudio) XVaudio.playSfx('whoosh', 0.35);
  };

  document.addEventListener('keydown', function (e) {
    if (active) {
      if (e.key === 'Escape') end(true);
      if (e.key === 'ArrowRight' || e.key === 'Enter') { idx++; startAt(idx); }
      if (e.key === 'ArrowLeft') { idx = Math.max(0, idx - 1); startAt(idx); }
      return;
    }
    if (e.key === '?' && !/input|textarea|select/i.test(document.activeElement.tagName)) {
      e.preventDefault(); window.XVStartTour();
    }
  });

  /* 右下角常驻帮助按钮 */
  function mountHelp() {
    if (document.getElementById('tourHelp')) return;
    var b = document.createElement('button');
    b.id = 'tourHelp'; b.className = 'tour-help'; b.type = 'button';
    b.title = '新手引导 / 快捷键 (?)'; b.innerHTML = '?';
    b.addEventListener('click', function (e) { e.stopPropagation(); window.XVStartTour(); });
    document.body.appendChild(b);
  }

  function init() {
    mountHelp();
    if (!store('xv_tour_done')) setTimeout(function () { if (!active) window.XVStartTour(); }, 1100);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
