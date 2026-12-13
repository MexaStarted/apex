/* APEX激やばツール Service Worker: network-first（常に最新を優先、オフライン時のみキャッシュ） */
var C='apex-v3';
self.addEventListener('install',function(e){self.skipWaiting();});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k!==C&&(k.indexOf('apex-')===0||k.indexOf('dash2-')===0);}).map(function(k){return caches.delete(k);}));}));self.clients.claim();});
self.addEventListener('fetch',function(e){
 if(e.request.method!=='GET')return;
 var u=e.request.url;
 if(u.indexOf('script.google.com')>=0||u.indexOf('script.googleusercontent.com')>=0)return;
 if(u.indexOf(location.origin)!==0)return;
 if(u.indexOf('/dashboard.html')>=0||u.indexOf('/ad-rect.html')>=0)return;
 e.respondWith(fetch(e.request).then(function(r){if(r&&r.ok){var cl=r.clone();caches.open(C).then(function(c){c.put(e.request,cl);});}return r;}).catch(function(){return caches.match(e.request).then(function(m){return m||(e.request.mode==='navigate'?caches.match('./'):Response.error());});}));
});
