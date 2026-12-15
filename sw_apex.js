/* APEX激やばツール Service Worker: network-first（常に最新を優先、オフライン時のみキャッシュ） */
var C='apex-v50';
self.addEventListener('install',function(e){self.skipWaiting();});
self.addEventListener('message',function(e){var _so='';try{_so=new URL(e.source&&e.source.url).origin;}catch(err){}if(_so!==location.origin)return;if(e.data&&e.data.type==='SKIP_WAITING')self.skipWaiting();});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k!==C&&(k.indexOf('apex-')===0||k.indexOf('dash2-')===0);}).map(function(k){return caches.delete(k);}));}).then(function(){return self.clients.claim();}).then(function(){if(self.registration.navigationPreload)return self.registration.navigationPreload.enable();}));});
self.addEventListener('fetch',function(e){
 if(e.request.method!=='GET')return;
 if(e.request.headers.get('range'))return;
 if(e.request.cache==='only-if-cached'&&e.request.mode!=='same-origin')return;
 var u;
 try{u=new URL(e.request.url);}catch(err){return;}
 if(u.origin!==location.origin)return;
 if(u.pathname.indexOf('/.well-known/')!==-1)return;
 if(/\/(dashboard\.html|ad-rect\.html|feed\.xml|sitemap\.xml|robots\.txt|security\.txt|manifest(_apex)?\.json|news-sitemap\.xml|opensearch\.xml|humans\.txt)$/.test(u.pathname))return;
 var sens=/[?&](?:uid|r|d|q)=/.test(u.search)||/[?&]v=(?:mypage|settings|daiko|job|mons)(?:&|$)/.test(u.search)||/[?&](?:utm_[a-z]+|gclid|fbclid|msclkid|yclid)=/.test(u.search)||/[?&](?:mtm_|pk_)[a-z]+=/.test(u.search)||/[?&]hsa_[a-z]+=/.test(u.search)||/[?&](?:gbraid|wbraid|dclid|twclid|ttclid|li_fat_id)=/.test(u.search)||/[?&](?:igshid|epik|rdt_cid|ScCid|srsltid)=/.test(u.search)||/[?&](?:mc_cid|mc_eid|oly_enc_id|rb_clickid|ef_id|vero_id)=/.test(u.search)||/[?&](?:ysclid|ymclid|hmb_campaign|hmb_medium|hmb_source|adjust_t|appmetrica_tracking_id|clickid|subid|aff_sub)=/.test(u.search)||/[?&](?:af_id|af_sub[1-5]|af_channel|af_c_id|af_adset_id|af_ad_id)=/.test(u.search)||/[?&](?:piwik_campaign|matomo_campaign|ns_source|ns_fee|trk_module|trk_sid)=/.test(u.search)||/[?&](?:af_id|af_sub[1-5]|af_channel|af_c_id|af_adset_id|af_ad_id)=/.test(u.search)||/[?&](?:_branch_referrer|branch_referrer|ko_click_id|kochava_click_id|singular_click_id|tenjin_click_id|af_click_id|install_referrer|adjust_adid|adjust_tracker)=/.test(u.search)||/[?&](?:elqTrackId|elqTrack|elqCampaignId|pi_campaign_id|pi_content_id|sfmc_id|sfmc_activityid|ved|uact|sxsrf|ei|iflsig)=/.test(u.search)||/[?&](?:ajs_uid|ajs_aid|ajs_event|vgo_ee|iterbl_campaign|wzrk_c|wzrk_id|moe_campaign|onesignal_id|braze_id|xnpe_id|dy_id)=/.test(u.search)||/[?&](?:token|auth|session|password|passwd|secret|api_key|access_token)=/.test(u.search)||/[?&](?:code|otp|nonce|state)=/.test(u.search)||/[?&](?:refresh_token|id_token|jwt|signature|client_secret)=/.test(u.search)||/[?&](?:email|phone|tel)=/.test(u.search);
 var cacheable=e.request.mode==='navigate'||/\.(?:html|css|js|png|svg|jpg|jpeg|webp|ico)$/.test(u.pathname);
 if(!cacheable)return;
 var isImg=['image','style','font','script'].indexOf(e.request.destination)!==-1||/\.(?:png|svg|ico|jpg|jpeg|webp|css|js|woff2?)$/.test(u.pathname);
 e.respondWith((isImg?caches.match(e.request,{ignoreVary:true}).then(function(m){var net=fetch(e.request,{credentials:'same-origin',redirect:'follow'});if(m){e.waitUntil(net.then(function(r){if(!sens&&r&&r.ok&&!r.redirected&&r.type==='basic'&&r.status===200&&!/no-store|private/i.test(r.headers.get('cache-control')||'')&&!r.headers.get('set-cookie')&&r.headers.get('vary')!=='*'){var cl=r.clone();return caches.open(C).then(function(c){return c.put(e.request,cl);});}}).catch(function(){}));return m;}return net;}):(e.preloadResponse?e.preloadResponse.then(function(pr){return pr||fetch(e.request,{credentials:'same-origin',redirect:'follow'});}).catch(function(){return fetch(e.request,{credentials:'same-origin',redirect:'follow'});}):fetch(e.request,{credentials:'same-origin',redirect:'follow'}))).then(function(r){
   if(!sens&&r&&r.ok&&!r.redirected&&r.type==='basic'&&r.status===200&&!/no-store|private/i.test(r.headers.get('cache-control')||'')&&!r.headers.get('set-cookie')&&r.headers.get('vary')!=='*'){var cl=r.clone();e.waitUntil(caches.open(C).then(function(c){return c.put(e.request,cl);}).catch(function(){}));}
   return r;
 }).catch(function(){return caches.match(e.request,{ignoreVary:true}).then(function(m){return m||(e.request.mode==='navigate'?caches.match(e.request,{ignoreSearch:true}).then(function(m2){return m2||caches.match('./');}):Response.error());});}));
});
