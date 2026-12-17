/* 学测通关 Service Worker：静态资源 + 题库 + 知识库离线缓存 */
const CACHE = 'xuetong-v2';
const CORE = [
  './', './index.html', './manifest.webmanifest',
  './data/all_bank.json', './data/knowledge.json', './data/bank.json',
  './vendor/skulpt.min.js', './vendor/skulpt-stdlib.js',
  './icons/icon-192.png', './icons/icon-512.png',
  './icons/icon-maskable-192.png', './icons/icon-maskable-512.png'
];

self.addEventListener('install', e => {
  // 首屏只缓存小而关键的页面资源；题库/知识库/Skulpt 等大文件交给 activate 后台预缓存，避免抢占首次加载带宽
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(['./','./index.html','./manifest.webmanifest']).catch(()=>{})).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()).then(() => {
    // 后台逐项预缓存大文件，失败不影响已缓存内容
    const BIG = ['./data/all_bank.json','./data/knowledge.json','./data/bank.json','./vendor/skulpt.min.js','./vendor/skulpt-stdlib.js','./icons/icon-192.png','./icons/icon-512.png','./icons/icon-maskable-192.png','./icons/icon-maskable-512.png'];
    caches.open(CACHE).then(c => Promise.allSettled(BIG.map(u => c.add(u))));
  }));
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return; // CDN 交给浏览器默认缓存

  // 导航请求：网络优先，失败回退缓存首页
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then(r => {
      const copy = r.clone(); caches.open(CACHE).then(c => c.put('./index.html', copy)); return r;
    }).catch(() => caches.match('./index.html')));
    return;
  }
  // 静态资源：缓存优先，后台更新
  e.respondWith(caches.match(req).then(hit => {
    const net = fetch(req).then(r => {
      if (r && r.status === 200) caches.open(CACHE).then(c => c.put(req, r.clone()));
      return r;
    }).catch(() => hit);
    return hit || net;
  }));
});
