/* 玄帷 · 管理入口下拉菜单交互（署名玄编）
 * 不依赖框架；退出登录统一清除 localStorage 登录态；锁定门禁走 XVGate.lock()。
 */
(function () {
  'use strict';
  function $(id) { return document.getElementById(id); }
  var wrap = $('xvAdminMenu'), toggle = $('xvAmToggle'), drop = $('xvAmDrop');

  function open() { if (wrap) { wrap.classList.add('open'); toggle && toggle.setAttribute('aria-expanded', 'true'); } }
  function close() { if (wrap) { wrap.classList.remove('open'); toggle && toggle.setAttribute('aria-expanded', 'false'); } }
  function isOpen() { return !!(wrap && wrap.classList.contains('open')); }

  if (toggle) {
    toggle.addEventListener('click', function (e) {
      e.preventDefault(); e.stopPropagation();
      isOpen() ? close() : open();
    });
  }
  // 点击外部关闭
  document.addEventListener('click', function (e) {
    if (isOpen() && wrap && !wrap.contains(e.target)) close();
  });
  // Esc 关闭
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && isOpen()) { close(); toggle && toggle.focus(); }
  });
  // 下拉内链接点击后关闭
  if (drop) drop.addEventListener('click', function (e) {
    if (e.target.closest('a') && e.target.id !== 'xvAmExit' && e.target.id !== 'xvAmLock') close();
  });

  // 退出登录：清除本机登录态（与 xv_social.js 的 renderAuth 登出逻辑一致）
  var exit = $('xvAmExit');
  if (exit) exit.addEventListener('click', function () {
    close();
    if (window.XVLogout) window.XVLogout({ lockGate: true });
    else {
      try { Object.keys(localStorage).forEach(function (k) { if (k.indexOf('xuanveil:') === 0) localStorage.removeItem(k); }); } catch (err) {}
      location.href = '/';
    }
  });

  // 锁定门禁：清除观测台口令并刷新
  var lock = $('xvAmLock');
  if (lock) lock.addEventListener('click', function () {
    close();
    if (window.XVGate && window.XVGate.lock) window.XVGate.lock();
    else { try { sessionStorage.removeItem('xv_gate_code'); } catch (err) {} location.reload(); }
  });
})();
