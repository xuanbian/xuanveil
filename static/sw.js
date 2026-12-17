/* 玄帷 · Service Worker — 离线优先，缓存静态资源与已访问页面 */
const CACHE = 'xuanveil-v3';
const STATIC_ASSETS = [
  '/', '/static/css/main.css', '/static/js/main.js', '/static/js/ambient.js',
  '/static/images/hero_eye.webp', '/static/images/bg_texture.webp',
  '/static/manifest.webmanifest', '/offline'
];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(STATIC_ASSETS).catch(() => {})).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  // API / 动态端点：网络优先，不缓存
  if (url.pathname.startsWith('/api') || url.pathname.includes('?') || url.pathname.endsWith('.xml') || url.pathname.endsWith('.json')) {
    return;
  }
  // 静态资源：缓存优先
  if (url.pathname.startsWith('/static/')) {
    e.respondWith(caches.match(req).then((hit) => hit || fetch(req).then((res) => {
      const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); return res;
    }).catch(() => caches.match('/static/images/bg_texture.webp'))));
    return;
  }
  // 页面：网络优先，失败回退缓存/离线页
  e.respondWith(fetch(req).then((res) => {
    const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); return res;
  }).catch(() => caches.match(req).then((hit) => hit || caches.match('/offline'))));
});
