/* 玄帷 · Service Worker — 代码网络优先(保证更新即时生效) + 素材缓存优先(离线可用)，署名玄编 */
const CACHE = 'xuanveil-v4';
const SHELL = ['/', '/offline', '/static/manifest.webmanifest'];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE)
      .then((c) => c.addAll(SHELL).catch(() => {}))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('message', (e) => {
  if (e.data && e.data.type === 'SKIP_WAITING') self.skipWaiting();
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  // API / 查询 / XML / JSON：完全不缓存
  if (url.pathname.startsWith('/api') || url.pathname.includes('?') ||
      url.pathname.endsWith('.xml') || url.pathname.endsWith('.json')) {
    return;
  }
  const path = url.pathname;
  // 代码文件（JS/CSS/HTML）：网络优先，后台更新缓存 —— 保证改版立即生效，离线回退缓存
  const isCode = path.endsWith('.js') || path.endsWith('.css') || path.endsWith('.webmanifest') ||
                 path === '/' || (!path.includes('.') && !path.startsWith('/static/'));
  if (isCode) {
    e.respondWith(
      fetch(req).then((res) => {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(req, copy));
        return res;
      }).catch(() => caches.match(req).then((hit) => hit || caches.match('/offline')))
    );
    return;
  }
  // 素材（图片/音视频/字体）：缓存优先，缺失时网络拉取并缓存
  if (path.startsWith('/static/')) {
    e.respondWith(
      caches.match(req).then((hit) => hit || fetch(req).then((res) => {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(req, copy));
        return res;
      }).catch(() => caches.match('/static/images/bg_texture.webp')))
    );
    return;
  }
  e.respondWith(fetch(req).catch(() => caches.match(req).then((hit) => hit || caches.match('/offline'))));
});
