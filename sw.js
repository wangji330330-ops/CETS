/* CET-4 冲刺 · Service Worker
   目标：离线可用 + 内容热更新（网络优先取内容，其它资源缓存优先） */
const CACHE = 'cet4-v1';
const SHELL = [
  './', 'index.html', 'assets/app.css', 'assets/app.js',
  'data/content.js', 'icon-192.png', 'icon-512.png', 'manifest.webmanifest'
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()).catch(() => {}));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  const hot = url.pathname.endsWith('content.json') || url.pathname.endsWith('version.json');
  if (hot) {
    // 版本与内容：网络优先，失败回缓存
    e.respondWith(
      fetch(e.request).then(r => {
        const copy = r.clone();
        caches.open(CACHE).then(c => c.put(e.request, copy));
        return r;
      }).catch(() => caches.match(e.request))
    );
    return;
  }
  e.respondWith(
    caches.match(e.request).then(hit => hit || fetch(e.request).then(r => {
      const copy = r.clone();
      caches.open(CACHE).then(c => c.put(e.request, copy));
      return r;
    }).catch(() => caches.match('index.html')))
  );
});