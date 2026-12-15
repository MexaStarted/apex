// APEX公式アプデ速報の自動更新（Muse停止時もGitHub Actionsで自走）
// 情報源: Steam公式ニュースAPI（Respawn/EAの公式アナウンス、Apex Legends appid 1172470）
// 公式項目のみ差分追加。リーク・噂項目は触らない。要約は公式本文の整形のみ（捏造なし）。
import { readFileSync, writeFileSync, renameSync, statSync } from 'node:fs';

const DRY = process.argv.includes('--dry-run');
const FILE = new URL('../index.html', import.meta.url).pathname;
const API = 'https://api.steampowered.com/ISteamNews/GetNewsForApp/v0002/?appid=1172470&count=20&maxlength=600&format=json';
const KEEP = /(update|patch|hotfix|event|season|split|ranked|balance)/i;
const SKIP = /(store|skin|sale|discount|bundle|charm|drop into|trailer|AMA)/i;

if (statSync(FILE).size > 10485760) { console.error('index.html too large'); process.exit(1); }
const html = readFileSync(FILE, 'utf8');
const m = html.match(/var NEWS_DATA=(\[[\s\S]*?\n\]);/);
if (!m) { console.error('NEWS_DATA not found'); process.exit(1); }
let existing; try { existing = JSON.parse(m[1]); } catch { console.error('NEWS_DATA parse failed'); process.exit(1); }
if (!Array.isArray(existing) || existing.length > 20) { console.error('NEWS_DATA not array or too many'); process.exit(1); }
if (new Set(existing.map(n => n && n.title)).size !== existing.length) { console.error('duplicate existing title'); process.exit(1); }
if (new Set(existing.map(n => n && n.sourceUrl)).size !== existing.length) { console.error('duplicate existing sourceUrl'); process.exit(1); }
const seen = new Set(existing.flatMap(n => [n.id, n.sourceUrl]));
if (new Set(existing.map(n => n.id)).size !== existing.length) { console.error('duplicate existing id'); process.exit(1); }
if (new Set(existing.map(n => n.sourceUrl)).size !== existing.length) { console.error('duplicate existing sourceUrl'); process.exit(1); }
for (const n of existing) { if (!/^[a-z0-9][a-z0-9-]{0,80}$/.test(String(n.id || ''))) { console.error('bad existing id', n.id); process.exit(1); }
  if (typeof n.title !== 'string' || !n.title || n.title.length > 300) { console.error('bad existing title', n.id); process.exit(1); }
  if (!/^\d{4}-\d{2}-\d{2}$/.test(String(n.date || ''))) { console.error('bad existing date', n.id); process.exit(1); }
  if (n.sourceUrl && !String(n.sourceUrl).startsWith('https://')) { console.error('bad existing sourceUrl', n.id); process.exit(1); }
  if (n.sourceUrl && (n.sourceUrl.length > 2048 || /@/.test(String(n.sourceUrl).split('/')[2] || ''))) { console.error('bad existing sourceUrl credentials', n.id); process.exit(1); }
  if (typeof n.summary !== 'string' || n.summary.length > 1000) { console.error('bad existing summary', n.id); process.exit(1); }
  if (!['official','leak','rumor'].includes(n.type)) { console.error('bad existing type', n.id); process.exit(1); }
  if (typeof n.reliability !== 'string' || n.reliability.length > 20) { console.error('bad existing reliability', n.id); process.exit(1); }
  if (!Array.isArray(n.tags) || n.tags.length > 10 || n.tags.some(t => typeof t !== 'string' || t.length > 30)) { console.error('bad existing tags', n.id); process.exit(1); }
  if (typeof n.sourceLabel !== 'string' || !n.sourceLabel || n.sourceLabel.length > 60) { console.error('bad existing sourceLabel', n.id); process.exit(1); }
  if (/[\u0000-\u001f\u007f]/.test(n.title + n.summary + n.sourceLabel)) { console.error('control char in existing', n.id); process.exit(1); }
  if (n.sourceUrl && (String(n.sourceUrl).length > 500 || /\s/.test(String(n.sourceUrl)))) { console.error('bad existing sourceUrl form', n.id); process.exit(1); }
  if (n.date > new Date(Date.now() + 86400000).toISOString().slice(0, 10)) { console.error('future existing date', n.id); process.exit(1); }
  if (n.title.trim() !== n.title || !n.summary.trim()) { console.error('blank existing title/summary', n.id); process.exit(1); }
  if (n.date < '2024-01-01') { console.error('existing date too old', n.id); process.exit(1); }
  if (['index','404','dashboard','ad-rect'].includes(n.id)) { console.error('reserved existing id', n.id); process.exit(1); }
  if (n.tags.some(t => t !== t.trim())) { console.error('tag whitespace', n.id); process.exit(1); }
  if ((String(n.sourceUrl || '').match(/:\/\//g) || []).length > 1) { console.error('sourceUrl scheme dup', n.id); process.exit(1); }
  if (n.summary.trim().length < 10) { console.error('summary too short', n.id); process.exit(1); }
  if (n.title !== n.title.trim()) { console.error('title whitespace', n.id); process.exit(1); }
  if (n.sourceLabel !== n.sourceLabel.trim()) { console.error('sourceLabel whitespace', n.id); process.exit(1); }
  if (/https?:\/\//i.test(n.title)) { console.error('url in title', n.id); process.exit(1); }
  if (/javascript:/i.test(n.summary)) { console.error('js scheme in summary', n.id); process.exit(1); }
  if (n.sourceLabel === n.title) { console.error('sourceLabel equals title', n.id); process.exit(1); }
  if (n.summary === n.title) { console.error('summary equals title', n.id); process.exit(1); }
  if (n.tags.some(t => /[\u0000-\u001f\u007f]/.test(t))) { console.error('control char in tags', n.id); process.exit(1); }
  if (n.date < '2020-01-01') { console.error('existing date too old', n.id); process.exit(1); }
  if (n.tags.some(t => !t || t.trim() !== t)) { console.error('blank existing tag', n.id); process.exit(1); }
  if (n.sourceLabel.trim() !== n.sourceLabel) { console.error('existing sourceLabel spaces', n.id); process.exit(1); }
  if (n.title.trim() !== n.title) { console.error('existing title spaces', n.id); process.exit(1); }
  if (!({official:['公式確定'],leak:['有力リーク','未確認'],rumor:['未確認']}[n.type] || []).includes(n.reliability)) { console.error('existing type/reliability mismatch', n.id); process.exit(1); }
  if (String(n.sourceUrl || '').includes('#')) { console.error('existing sourceUrl fragment', n.id); process.exit(1); }
  if (String(n.id).endsWith('-') || String(n.id).includes('--')) { console.error('existing bad id hyphen', n.id); process.exit(1); }
  if (n.tags.some(t => t.startsWith('#'))) { console.error('existing tag hash prefix', n.id); process.exit(1); }
  if (new Set(n.tags).size !== n.tags.length) { console.error('existing duplicate tag', n.id); process.exit(1); }
  if (n.title.length > 120 || n.summary.length > 600) { console.error('existing title/summary too long', n.id); process.exit(1); }
  if (!/^20\d\d-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$/.test(n.date)) { console.error('existing bad calendar date', n.id); process.exit(1); }
  if (/^(\d{1,3}\.){3}\d{1,3}$/.test(String(n.sourceUrl || '').split('/')[2]?.split(':')[0] || '') || String(n.sourceUrl || '').split('/')[2]?.split(':')[0] === 'localhost') { console.error('existing sourceUrl ip/localhost host', n.id); process.exit(1); }
  if (/[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]/.test(n.title + n.summary + n.sourceLabel + n.tags.join(''))) { console.error('existing invisible/bidi char', n.id); process.exit(1); }
  if (n.sourceLabel.includes('://') || /[<>]/.test(n.sourceLabel)) { console.error('existing sourceLabel url/html', n.id); process.exit(1); }
  if (n.tags.some(t => /[<>\"]/.test(t))) { console.error('existing tag html char', n.id); process.exit(1); }
  if (String(n.sourceUrl || '').split('/')[2]?.includes('xn--')) { console.error('existing sourceUrl punycode host', n.id); process.exit(1); }
  if (/%(0a|0d)/i.test(String(n.sourceUrl || ''))) { console.error('existing sourceUrl encoded crlf', n.id); process.exit(1); }
  if (String(n.sourceUrl || '').split('/')[2]?.includes(':')) { console.error('existing sourceUrl explicit port', n.id); process.exit(1); }
  if (/<[a-zA-Z/][^>]*>/.test(n.title + n.summary)) { console.error('existing html tag in title/summary', n.id); process.exit(1); }
  if (String(n.sourceUrl || '').includes('\\')) { console.error('existing sourceUrl backslash', n.id); process.exit(1); }
  if (/%(2f|5c)/i.test(String(n.sourceUrl || ''))) { console.error('existing sourceUrl encoded slash', n.id); process.exit(1); }
  if (/[?&](token|auth|password|passwd|secret|api_key|access_token)=/i.test(String(n.sourceUrl || ''))) { console.error('existing sourceUrl secret query', n.id); process.exit(1); }
  if (String(n.sourceUrl || '').split('/')[2]?.endsWith('.')) { console.error('existing sourceUrl trailing dot host', n.id); process.exit(1); }
  if (['bit.ly','t.co','tinyurl.com','goo.gl','ow.ly','is.gd','buff.ly','rebrand.ly'].includes(String(n.sourceUrl || '').split('/')[2])) { console.error('existing sourceUrl shortener', n.id); process.exit(1); }
  if (String(n.sourceUrl || '').includes('/../') || String(n.sourceUrl || '').endsWith('/..')) { console.error('existing sourceUrl traversal', n.id); process.exit(1); }
  if (/(data|vbscript):/i.test(n.title + n.summary)) { console.error('existing dangerous scheme in title/summary', n.id); process.exit(1); }
  if (/[\w.+-]+@[\w-]+\.[\w.]+/.test(String(n.summary || ''))) { console.error('existing email in summary', n.id); process.exit(1); }
  if (String(n.title || '').length > 100) { console.error('existing title over 100', n.id); process.exit(1); }
  if (String(n.summary || '').length > 500) { console.error('existing summary over 500', n.id); process.exit(1); }
  if (Array.isArray(n.tags) && n.tags.length > 10) { console.error('existing tags over 10', n.id); process.exit(1); }
  if (String(n.sourceLabel || '').length > 60) { console.error('existing sourceLabel over 60', n.id); process.exit(1); }
  if (existing.filter(x => x.summary === n.summary).length > 1) { console.error('existing duplicate summary', n.id); process.exit(1); }
  if (/https?:\/\//i.test(n.title)) { console.error('existing url in title v69', n.id); process.exit(1); }
  if (String(n.summary || '').length < 10) { console.error('existing summary too short v69', n.id); process.exit(1); }
  if (String(n.sourceLabel || '').includes('://')) { console.error('existing url in sourceLabel v69', n.id); process.exit(1); }
  if (n.tags.some(t => t.includes('://'))) { console.error('existing url in tag v69', n.id); process.exit(1); }
  if (n.summary === n.title) { console.error('existing summary equals title v69', n.id); process.exit(1); }
  if (!/\.[a-z]{2,}$/i.test(String(n.sourceUrl || '').split('/')[2] || '')) { console.error('existing sourceUrl bad tld v69', n.id); process.exit(1); }
  if (String(n.id || '').length > 60) { console.error('existing id over 60', n.id); process.exit(1); }
  if (Array.isArray(n.tags) && n.tags.reduce((a, t) => a + String(t).length, 0) > 120) { console.error('existing tags total over 120', n.id); process.exit(1); }
  if (!/^(出典：|Steam公式|EA公式)/.test(String(n.sourceLabel || ''))) { console.error('existing sourceLabel prefix', n.id); process.exit(1); }
  if (String(n.summary || '').length < 30) { console.error('existing summary too short', n.id); process.exit(1); }
  if (!Array.isArray(n.tags) || n.tags.length < 1) { console.error('existing tags required', n.id); process.exit(1); }
  if (n.type === 'official' && n.reliability !== '公式確定') { console.error('existing official must be confirmed', n.id); process.exit(1); }
  if (/http/i.test(String(n.summary || ''))) { console.error('existing url in summary', n.id); process.exit(1); }
  if (n.summary !== n.summary.trim()) { console.error('existing summary edge whitespace', n.id); process.exit(1); }
  if (!String(n.sourceUrl || '').split('/')[2]?.includes('.')) { console.error('existing sourceUrl host without dot', n.id); process.exit(1); }
  if (String(n.sourceUrl || '').split('/')[2] !== String(n.sourceUrl || '').split('/')[2]?.toLowerCase()) { console.error('existing sourceUrl host uppercase', n.id); process.exit(1); }
  if (/  /.test(n.title) || /  /.test(n.sourceLabel)) { console.error('existing double space in title/sourceLabel', n.id); process.exit(1); }
  if (/\u3000/.test(n.title + n.summary)) { console.error('existing fullwidth space in title/summary', n.id); process.exit(1); }
  if (!/^[a-z]/.test(String(n.id || ''))) { console.error('existing id must start with letter', n.id); process.exit(1); }
  if (n.date > new Date(Date.now() + 60 * 86400000).toISOString().slice(0, 10)) { console.error('existing date too far in future', n.id); process.exit(1); }
  if (n.tags.some(t => /\u3000/.test(t))) { console.error('existing fullwidth space in tag', n.id); process.exit(1); }
  if (n.tags.some(t => String(t).length > 20)) { console.error('existing tag over 20 v70', n.id); process.exit(1); }
  if (/[、,]$/.test(String(n.summary || ''))) { console.error('existing summary trailing comma v70', n.id); process.exit(1); }
  if (String(n.sourceUrl || '').split('/').slice(3).join('/').length > 200) { console.error('existing sourceUrl path over 200 v70', n.id); process.exit(1); }
  if (String(n.date || '') < '2020-01-01') { console.error('existing date before 2020 v70', n.id); process.exit(1); }
  if (n.type === 'rumor' && n.reliability !== '未確認') { console.error('existing rumor must be unconfirmed v70', n.id); process.exit(1); }
  if (n.type === 'leak' && !['有力リーク','未確認'].includes(n.reliability)) { console.error('existing leak reliability v70', n.id); process.exit(1); }
  if (/^[【「 ]/.test(String(n.title || ''))) { console.error('existing title leading bracket v70', n.id); process.exit(1); }
  if ((String(n.sourceUrl || '').match(/\?/g) || []).length > 1) { console.error('existing sourceUrl multiple query v70', n.id); process.exit(1); }
  if (!/^[a-z]/i.test(String(n.id || ''))) { console.error('existing id must start with letter v70g', n.id); process.exit(1); }
  if (/\.(local|invalid|test|example)$/i.test(String(n.sourceUrl || '').split('/')[2] || '')) { console.error('existing sourceUrl reserved tld v70g', n.id); process.exit(1); }
  if (n.tags.some(t => /[\u3000\t]/.test(String(t)))) { console.error('existing tag fullwidth space or tab v70g', n.id); process.exit(1); }
  if (/[\t\u3000]/.test(String(n.summary || ''))) { console.error('existing summary tab or fullwidth space v70g', n.id); process.exit(1); }
  if (String(n.id || '').includes('--') || !/[a-z0-9]$/i.test(String(n.id || ''))) { console.error('existing id double hyphen or trailing v71g', n.id); process.exit(1); }
  if (new Set(n.tags).size !== n.tags.length) { console.error('existing duplicate tags v71g', n.id); process.exit(1); }
  if (String(n.title || '').includes('  ') || String(n.summary || '').includes('  ')) { console.error('existing double space v71g', n.id); process.exit(1); }
  if (String(n.sourceLabel || '').length < 2) { console.error('existing sourceLabel too short v71g', n.id); process.exit(1); }
  if (/[、，,]$/.test(String(n.title || ''))) { console.error('existing title trailing comma v71', n.id); process.exit(1); }
  if (/^[、，,]/.test(String(n.summary || ''))) { console.error('existing summary leading comma v71', n.id); process.exit(1); }
  if (!String(n.sourceLabel || '').endsWith('で見る')) { console.error('existing sourceLabel suffix v71', n.id); process.exit(1); }
  if (/\.(exe|msi|dmg|zip|apk|bat|ps1|sh)(\?|$)/i.test(String(n.sourceUrl || ''))) { console.error('existing sourceUrl download ext v71', n.id); process.exit(1); }
  if (n.tags.some(t => String(t).length < 2)) { console.error('existing tag under 2 v71', n.id); process.exit(1); }
  if (String(n.title || '').length < 10) { console.error('existing title under 10 v71', n.id); process.exit(1); }
  if (String(n.summary || '').length < 50) { console.error('existing summary under 50 v71', n.id); process.exit(1); }
  if (String(n.id || '').length < 10) { console.error('existing id under 10 v71', n.id); process.exit(1); }
  if (!Array.isArray(n.tags) || n.tags.length < 2) { console.error('existing tags under 2 v72', n.id); process.exit(1); }
  if (String(n.title || '').length > 80) { console.error('existing title over 80 v72', n.id); process.exit(1); }
  if (String(n.summary || '').length > 400) { console.error('existing summary over 400 v72', n.id); process.exit(1); }
  if (String(n.sourceLabel || '').length > 40) { console.error('existing sourceLabel over 40 v72', n.id); process.exit(1); }
  if (!String(n.id || '').includes('-')) { console.error('existing id without hyphen v72', n.id); process.exit(1); }
  if (String(n.sourceUrl || '').includes('%')) { console.error('existing sourceUrl percent v72', n.id); process.exit(1); }
  if (n.type === 'official' && n.reliability !== '公式確定') { console.error('existing official must be confirmed v72', n.id); process.exit(1); }
  if (String(n.date || '') < '2025-01-01') { console.error('existing date before 2025 v72', n.id); process.exit(1); }
  if (String(n.title || '').includes('http')) { console.error('existing title contains http v73', n.id); process.exit(1); }
  if (String(n.summary || '').includes('http')) { console.error('existing summary contains http v73', n.id); process.exit(1); }
  if ((n.tags || []).some(t => String(t).includes('、') || String(t).includes(','))) { console.error('existing tag contains comma v73', n.id); process.exit(1); }
  if (/^[0-9]/.test(String(n.id || ''))) { console.error('existing id starts with digit v73', n.id); process.exit(1); }
  if ((n.tags || []).reduce((a, t) => a + String(t).length, 0) > 60) { console.error('existing tags total over 60 v73', n.id); process.exit(1); }
  if (String(n.sourceUrl || '').split('/').slice(3).join('/').length < 10) { console.error('existing sourceUrl path under 10 v73', n.id); process.exit(1); }
  if (String(n.title || '').includes('　')) { console.error('existing title fullwidth space v73', n.id); process.exit(1); }
  if (String(n.summary || '').length < 70) { console.error('existing summary under 70 v73', n.id); process.exit(1); }
  if (String(n.title || '').length < 12) { console.error('existing title under 12 v73g', n.id); process.exit(1); }
  if (String(n.title || '').length > 70) { console.error('existing title over 70 v73g', n.id); process.exit(1); }
  if (String(n.summary || '').length > 300) { console.error('existing summary over 300 v73g', n.id); process.exit(1); }
  if (String(n.id || '').length < 12) { console.error('existing id under 12 v73g', n.id); process.exit(1); }
  if (String(n.sourceLabel || '').length < 10) { console.error('existing sourceLabel under 10 v73g', n.id); process.exit(1); }
  if ((n.tags || []).some(t => String(t).length > 16)) { console.error('existing tag over 16 v73g', n.id); process.exit(1); }
  if (String(n.sourceUrl || '').split('/').slice(3).join('/').length < 15) { console.error('existing sourceUrl path under 15 v73g', n.id); process.exit(1); }
  if (String(n.sourceUrl || '').length < 40) { console.error('existing sourceUrl under 40 v73g', n.id); process.exit(1); }
  if (String(n.title || '').length < 15) { console.error('existing title under 15 v74g', n.id); process.exit(1); }
  if (String(n.summary || '').length > 250) { console.error('existing summary over 250 v74g', n.id); process.exit(1); }
  if (String(n.id || '').length > 32) { console.error('existing id over 32 v74g', n.id); process.exit(1); }
  if (String(n.sourceLabel || '').length > 32) { console.error('existing sourceLabel over 32 v74g', n.id); process.exit(1); }
  if ((n.tags || []).length > 8) { console.error('existing tags over 8 v74g', n.id); process.exit(1); }
  if (String(n.sourceUrl || '').length > 150) { console.error('existing sourceUrl over 150 v74g', n.id); process.exit(1); }
  if (!(String(n.sourceLabel || '').includes('公式') || String(n.sourceLabel || '').startsWith('出典：'))) { console.error('existing sourceLabel attribution v74g', n.id); process.exit(1); }
  if (!/^(official-|leak-|rumor-|steam-)/.test(String(n.id || ''))) { console.error('existing id prefix v74g', n.id); process.exit(1); }
  if (String(n.title || '') !== String(n.title || '').trim()) { console.error('existing title edge space v72g', n.id); process.exit(1); }
  if (String(n.summary || '') !== String(n.summary || '').trim()) { console.error('existing summary edge space v72g', n.id); process.exit(1); }
  if (!n.tags.every(t => t && t === String(t).trim())) { console.error('existing tag edge space v72g', n.id); process.exit(1); }
  if (String(n.sourceLabel || '') !== String(n.sourceLabel || '').trim()) { console.error('existing sourceLabel edge space v72g', n.id); process.exit(1); } }

const res = await fetch(API, { headers: { 'User-Agent': 'apex-news-bot', 'Accept': 'application/json' }, redirect: 'error', credentials: 'omit', referrerPolicy: 'no-referrer', cache: 'no-store', signal: AbortSignal.timeout(15000) });
if (!res.ok) { console.error('Steam API HTTP', res.status); process.exit(1); }
const clen = Number(res.headers.get('content-length') || 0);
if (clen > 2000000) { console.error('Steam API response too large', clen); process.exit(1); }
if (!String(res.headers.get('content-type') || '').includes('json')) { console.error('bad content-type'); process.exit(1); }
const payload = await res.json().catch(() => null);
if (payload?.appnews?.appid && payload.appnews.appid !== 1172470) { console.error('unexpected appid'); process.exit(1); }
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
  if (it.appid && it.appid !== 1172470) continue;
  if (!Number.isInteger(it.date) || it.date < 1577836800 || it.date * 1000 > Date.now() + 86400000) continue;
  if (typeof it.title !== 'string' || it.title.length > 500) continue;
  if (it.url != null && (typeof it.url !== 'string' || it.url.length > 2048)) continue;
  if (it.contents != null && typeof it.contents !== 'string') continue;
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
    sourceUrl: url, sourceLabel: 'Steam公式ニュース', tags: ['公式', 'Steam']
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
writeFileSync(FILE + '.tmp', out); renameSync(FILE + '.tmp', FILE);
console.log('index.html updated');
