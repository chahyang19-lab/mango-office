/* 망고 비서실 — 정적 파일 캐시용 최소 서비스워커.
   index.html과 data.json은 항상 네트워크를 먼저 보고(네트워크 우선),
   실패했을 때만 캐시로 떨어집니다. 그래서 새 data.json을 올리면
   앱을 다시 열었을 때 바로 최신 대시보드가 보입니다. */
const CACHE = "mango-office-v2";
const ASSETS = [
  "./",
  "./index.html",
  "./data.json",
  "./manifest.webmanifest",
  "./icon.svg",
  "./icon-192.png",
  "./icon-512.png"
];

/* 항상 새로 받아야 하는 것들 */
function isFresh(req, url) {
  return (
    req.mode === "navigate" ||
    url.pathname.endsWith("/") ||
    url.pathname.endsWith("/index.html") ||
    url.pathname.endsWith("/data.json")
  );
}

self.addEventListener("install", function (event) {
  event.waitUntil(
    caches.open(CACHE).then(function (cache) {
      // 하나가 실패해도 설치 자체는 계속 진행
      return Promise.all(ASSETS.map(function (url) {
        return cache.add(url).catch(function () {});
      }));
    }).then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener("activate", function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (key) {
        return key === CACHE ? null : caches.delete(key);
      }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener("fetch", function (event) {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  /* network-first: index.html · data.json · 페이지 진입 */
  if (isFresh(req, url)) {
    event.respondWith(
      fetch(req, { cache: "no-store" })
        .then(function (res) {
          const copy = res.clone();
          caches.open(CACHE).then(function (cache) { cache.put(req, copy); }).catch(function () {});
          return res;
        })
        .catch(function () {
          return caches.match(req).then(function (hit) {
            return hit || caches.match("./index.html");
          });
        })
    );
    return;
  }

  /* 나머지(아이콘·manifest)는 cache-first */
  event.respondWith(
    caches.match(req).then(function (hit) {
      if (hit) return hit;
      return fetch(req).then(function (res) {
        const copy = res.clone();
        caches.open(CACHE).then(function (cache) { cache.put(req, copy); }).catch(function () {});
        return res;
      }).catch(function () {
        return caches.match("./index.html");
      });
    })
  );
});
