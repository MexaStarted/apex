// APEX公式アプデ速報の自動更新（Muse停止時もGitHub Actionsで自走）
// 情報源: Steam公式ニュースAPI（Respawn/EAの公式アナウンス、Apex Legends appid 1172470）
// 公式項目のみ差分追加。リーク・噂項目は触らない。要約は公式本文の整形のみ（捏造なし）。
import { readFileSync, writeFileSync } from 'node:fs';

const DRY = process.argv.includes('--dry-run');
const FILE = new URL('../index.html', import.meta.url).pathname;
const API = 'https://api.steampowered.com/ISteamNews/GetNewsForApp/v0002/?appid=1172470&count=20&maxlength=600&format=json';
const KEEP = /(update|patch|hotfix|event|season|split|ranked|balance)/i;
const SKIP = /(store|skin|sale|discount|bundle|charm|drop into|trailer|AMA)/i;

const html = readFileSync(FILE, 'utf8');
const m = html.match(/var NEWS_DATA=(\[[\s\S]*?\n\]);/);
if (!m) { console.error('NEWS_DATA not found'); process.exit(1); }
let existing; try { existing = JSON.parse(m[1]); } catch { console.error('NEWS_DATA parse failed'); process.exit(1); }
if (!Array.isArray(existing)) { console.error('NEWS_DATA not array'); process.exit(1); }
const seen = new Set(existing.flatMap(n => [n.id, n.sourceUrl]));
for (const n of existing) { if (!/^[a-z0-9][a-z0-9-]{0,80}$/.test(String(n.id || ''))) { console.error('bad existing id', n.id); process.exit(1); }
  if (typeof n.title !== 'string' || !n.title || n.title.length > 300) { console.error('bad existing title', n.id); process.exit(1); }
  if (!/^\d{4}-\d{2}-\d{2}$/.test(String(n.date || ''))) { console.error('bad existing date', n.id); process.exit(1); }
  if (n.sourceUrl && !String(n.sourceUrl).startsWith('https://')) { console.error('bad existing sourceUrl', n.id); process.exit(1); }
  if (typeof n.summary !== 'string' || n.summary.length > 1000) { console.error('bad existing summary', n.id); process.exit(1); }
  if (!['official','leak','rumor'].includes(n.type)) { console.error('bad existing type', n.id); process.exit(1); }
  if (typeof n.reliability !== 'string' || n.reliability.length > 20) { console.error('bad existing reliability', n.id); process.exit(1); } }

const res = await fetch(API, { headers: { 'User-Agent': 'apex-news-bot' }, redirect: 'error', signal: AbortSignal.timeout(15000) });
if (!res.ok) { console.error('Steam API HTTP', res.status); process.exit(1); }
const clen = Number(res.headers.get('content-length') || 0);
if (clen > 2000000) { console.error('Steam API response too large', clen); process.exit(1); }
const payload = await res.json().catch(() => null);
const items = Array.isArray(payload?.appnews?.newsitems) ? payload.appnews.newsitems.slice(0, 20) : [];
if (!items.length) { console.error('no news items'); process.exit(1); }

const clean = s => String(s || '').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/g, ' ')
  .replace(/\[img\][^\[]*\[\/img\]/g, ' ')
  .replace(/\[[^\]]+\]/g, ' ')
  .replace(/https?:\/\/\S+/g, ' ')
  .replace(/\s+/g, ' ').trim();

let added = 0;
for (const it of items) {
  if (!it || typeof it !== 'object') continue;
  if (it.feedname !== 'steam_community_announcements') continue;
  if (!/^\d{1,20}$/.test(String(it.gid || ''))) continue;
  if (!Number.isFinite(it.date) || it.date < 1577836800 || it.date * 1000 > Date.now() + 86400000) continue;
  if (typeof it.title !== 'string' || it.title.length > 500) continue;
  if (!KEEP.test(it.title) || SKIP.test(it.title)) continue;
  if (!clean(it.title)) continue;
  const id = 'steam-' + it.gid;
  const url = 'https://store.steampowered.com/news/app/1172470/view/' + it.gid;
  if (seen.has(id) || seen.has(url)) continue;
  const date = new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Tokyo'}).format(new Date(it.date*1000));
  let summary = clean(typeof it.contents === 'string' ? it.contents.slice(0, 20000) : '');
  if (summary.length > 220) summary = summary.slice(0, 217) + '…';
  if (!summary) summary = '公式アナウンスが公開されました。詳細は出典先をご確認ください。';
  existing.push({
    id, date, type: 'official', reliability: '公式確定',
    title: (clean(it.title).replace(/^Apex Legends[:™\s]*/i, '').trim() || clean(it.title)).slice(0, 200),
    summary: '【公式発表】' + summary,
    sourceUrl: url, tags: ['公式', 'Steam']
  });
  seen.add(id); added++;
  console.log('ADD', date, it.title);
}
// 新しい順・最大20件（リーク/噂は保持しつつ公式で押し出されすぎないよう全体上限のみ）
existing.sort((a, b) => b.date.localeCompare(a.date));
const capped = existing.slice(0, 20);
console.log(`fetched=${items.length} added=${added} total=${capped.length}`);
if (!added) { console.log('no change'); process.exit(0); }
const block = 'var NEWS_DATA=' + JSON.stringify(capped, null, 1).replace(/</g, '\\u003c') + ';';
const out = html.replace(m[0], () => block);
if (out === html) { console.error('replace failed'); process.exit(1); }
if (DRY) { console.log('[dry-run] would update index.html'); process.exit(0); }
writeFileSync(FILE, out);
console.log('index.html updated');
