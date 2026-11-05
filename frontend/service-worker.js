// GoSafe&Lux Offline-First Service Worker
const CACHE_NAME = 'gosafe-lux-v1';
const STATIC_ASSETS = [
  '/',
  '/admin',
  '/static/styles.css',
  '/static/app.js',
  '/static/manifest.json',
  '/api/emergency'
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(STATIC_ASSETS))
  );
  self.skipWaiting();
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) => {
      return Promise.all(
        keys.map((key) => {
          if (key !== CACHE_NAME) return caches.delete(key);
        })
      );
    })
  );
  self.clients.claim();
});

self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);

  // For chat and corrections, try network first
  if (url.pathname.startsWith('/api/chat') || url.pathname.startsWith('/api/corrections')) {
    e.respondWith(
      fetch(e.request).catch(() => {
        return new Response(JSON.stringify({
          reply: "⚠️ You are offline. Please reconnect to cellular or Wi-Fi to search live transit routes. You can still access emergency helplines.",
          mode: "city",
          grounded: false,
          routes_found: 0,
          routes: []
        }), {
          headers: { 'Content-Type': 'application/json' }
        });
      })
    );
    return;
  }

  // Stale-while-revalidate for static shell and emergency contacts
  e.respondWith(
    caches.match(e.request).then((cachedResponse) => {
      const fetchPromise = fetch(e.request).then((networkResponse) => {
        if (networkResponse && networkResponse.status === 200) {
          caches.open(CACHE_NAME).then((cache) => cache.put(e.request, networkResponse.clone()));
        }
        return networkResponse;
      }).catch(() => cachedResponse);

      return cachedResponse || fetchPromise;
    })
  );
});

