// Dance-Finder Service Worker - App Shell Cache

const CACHE_NAME = "dancefinder-v1";
const APP_SHELL = [
    "/",
    "/static/style.css",
    "/static/app.js",
    "/static/manifest.webmanifest",
    "/static/icon.svg",
];

self.addEventListener("install", (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then((cache) => cache.addAll(APP_SHELL))
    );
    self.skipWaiting();
});

self.addEventListener("activate", (event) => {
    event.waitUntil(
        caches.keys().then((keys) =>
            Promise.all(
                keys
                    .filter((key) => key !== CACHE_NAME)
                    .map((key) => caches.delete(key))
            )
        )
    );
    self.clients.claim();
});

self.addEventListener("fetch", (event) => {
    if (event.request.method !== "GET") return;
    // API calls: network first
    if (event.request.url.includes("/api/") || event.request.url.includes("/health")) {
        event.respondWith(
            fetch(event.request).catch(() =>
                new Response(JSON.stringify({ error: "offline" }), {
                    status: 503,
                    headers: { "Content-Type": "application/json" },
                })
            )
        );
        return;
    }
    // Static assets: cache first
    event.respondWith(
        caches.match(event.request).then((cached) => {
            return cached || fetch(event.request).then((response) => {
                return caches.open(CACHE_NAME).then((cache) => {
                    cache.put(event.request, response.clone());
                    return response;
                });
            });
        })
    );
});
