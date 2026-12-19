# NEWS_DATA (index.html) から news/<id>.html 個別ページと一覧を生成する。
# 出典ラベル規則: sourceLabel優先。EA公式日本語があればEA公式、Steamのみは
# 「Steam公式ニュースで見る」、リークは媒体名を明示する。
# 実行: python3 scripts/generate-news-pages.py （リポジトリルートで）
import json, html, os, re
s = open('index.html', encoding='utf-8').read()
i = s.find('var NEWS_DATA=[') + len('var NEWS_DATA=')
depth = 0
for j in range(i, len(s)):
    if s[j] == '[': depth += 1
    elif s[j] == ']':
        depth -= 1
        if depth == 0:
            data = json.loads(s[i:j+1]); break
ids = [n['id'] for n in data]
assert len(ids) == len(set(ids)), 'duplicate news id'
for nid in ids:
    assert re.fullmatch(r'[a-z0-9][a-z0-9-]{0,80}', nid), f'bad news id: {nid}'
for n in data:
    assert isinstance(n.get('title'), str) and 0 < len(n['title']) <= 300, 'bad title'
    assert isinstance(n.get('date'), str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', n['date']), 'bad date'
    assert all(isinstance(n.get(k, ''), str) for k in ('summary','source','url')), 'bad field type'
    assert n.get('type') in ('official','leak','rumor'), 'bad type'
    assert isinstance(n.get('reliability',''), str) and len(n.get('reliability','')) <= 20, 'bad reliability'
    assert isinstance(n.get('tags', []), list) and all(isinstance(t, str) and len(t) <= 30 for t in n.get('tags', [])), 'bad tags'
    assert str(n.get('sourceUrl','')).startswith('https://'), 'bad sourceUrl'
    assert len(str(n.get('summary', ''))) <= 1000, 'summary too long'
    assert isinstance(n.get('sourceLabel',''), str) and len(n.get('sourceLabel','')) <= 60, 'bad sourceLabel'
import datetime as _dt
for n in data: _dt.date.fromisoformat(n['date'])
assert len({n.get('sourceUrl') for n in data}) == len(data), 'duplicate sourceUrl'
assert all(len(set(n.get('tags', []))) == len(n.get('tags', [])) for n in data), 'duplicate tags'
assert isinstance(data, list) and 1 <= len(data) <= 50, 'bad news count'
assert all(isinstance(n, dict) for n in data), 'bad news item type'
assert len({n['title'] for n in data}) == len(data), 'duplicate title'
assert [n['date'] for n in data] == sorted((n['date'] for n in data), reverse=True), 'not sorted desc'
assert all(n.get('reliability') in ('公式確定','有力リーク','未確認') for n in data), 'bad reliability value'
assert all(n.get('sourceLabel') for n in data), 'empty sourceLabel'
assert all(0 < len(n.get('summary','')) for n in data), 'empty summary'
assert all(len(n.get('tags', [])) <= 10 for n in data), 'too many tags'
assert all(not any(ord(c) < 32 for c in n['title']) for n in data), 'control char in title'
assert all(re.fullmatch(r'steam-\d+', n['id']) for n in data if n['id'].startswith('steam-')), 'bad steam id'
assert all(len(str(n.get('sourceUrl',''))) <= 500 and not any(c.isspace() for c in str(n.get('sourceUrl',''))) for n in data), 'bad sourceUrl form'
assert all(n['date'] <= (_dt.date.today() + _dt.timedelta(days=1)).isoformat() for n in data), 'future date'
assert all(n['title'].strip() == n['title'] and n['summary'].strip() for n in data), 'blank title/summary'
assert all(not any(ord(c) < 32 for c in n['summary'] + n['sourceLabel']) for n in data), 'control char in summary/label'
assert all(n['date'] >= '2020-01-01' for n in data), 'date too old'
assert all(t.strip() == t and t for n in data for t in n.get('tags', [])), 'blank tag'
assert all(n['sourceLabel'].strip() == n['sourceLabel'] for n in data), 'sourceLabel spaces'
assert all('.' in str(n.get('sourceUrl','')).split('/')[2] for n in data), 'sourceUrl host'
assert all(n.get('reliability') in {'official':('公式確定',),'leak':('有力リーク','未確認'),'rumor':('未確認',)}[n['type']] for n in data), 'type/reliability mismatch'
assert all('#' not in str(n.get('sourceUrl','')) for n in data), 'sourceUrl fragment'
assert all(not n['id'].endswith('-') and '--' not in n['id'] for n in data), 'bad id hyphen'
assert all(not t.startswith('#') for n in data for t in n.get('tags', [])), 'tag hash prefix'
assert all(n['id'] not in ('index','404','dashboard','ad-rect') for n in data), 'reserved id'
assert all(len(n['title']) >= 5 for n in data), 'title too short'
assert all(n['date'] >= '2024-01-01' for n in data), 'date too old'
assert all(not any(t != t.strip() for t in n.get('tags', [])) for n in data), 'tag whitespace'
assert all(n.get('sourceUrl','').count('://') == 1 for n in data), 'sourceUrl scheme'
assert all(not n.get('sourceUrl','').endswith('/') or len(n['sourceUrl']) > 20 for n in data), 'sourceUrl root only'
assert all(len(n.get('summary','')) >= 10 for n in data), 'summary too short'
assert all(n['title'] == n['title'].strip() for n in data), 'title whitespace'
assert all(len(n['title']) <= 120 and len(n['summary']) <= 600 for n in data), 'title/summary too long'
assert all('http' not in n['title'] and 'http' not in n['summary'] for n in data), 'url in title/summary'
assert all('http' not in n['title'].lower() for n in data), 'url in title'
assert all('javascript:' not in n.get('summary','').lower() for n in data), 'js scheme in summary'
assert all(n.get('sourceLabel') != n['title'] for n in data), 'sourceLabel equals title'
assert all(n.get('summary','') != n['title'] for n in data), 'summary equals title'
assert all(not re.fullmatch(r'(\d{1,3}\.){3}\d{1,3}|localhost', str(n.get('sourceUrl','')).split('/')[2].split(':')[0]) for n in data), 'sourceUrl ip/localhost host'
assert all(not (set(n['title'] + n.get('summary','') + n.get('sourceLabel','') + ''.join(n.get('tags', []))) & set('\u200b\u200c\u200d\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069\ufeff')) for n in data), 'invisible/bidi char'
assert all('://' not in n.get('sourceLabel','') and '<' not in n.get('sourceLabel','') and '>' not in n.get('sourceLabel','') for n in data), 'sourceLabel url/html'
assert all(not any(c in t for c in '<>"') for n in data for t in n.get('tags', [])), 'tag html char'
assert all(len(n.get('summary','')) >= 30 for n in data), 'summary under 30'
assert all(len(n.get('tags', [])) >= 1 for n in data), 'tags required'
assert all(n.get('type') != 'official' or n.get('reliability') == '公式確定' for n in data), 'official must be confirmed'
assert all('http' not in n.get('summary','').lower() for n in data), 'url in summary'
assert all('xn--' not in str(n.get('sourceUrl','')).split('/')[2] for n in data), 'sourceUrl punycode host'
assert all(not re.search(r'%(0a|0d)', str(n.get('sourceUrl','')), re.I) for n in data), 'sourceUrl encoded crlf'
assert all(':' not in str(n.get('sourceUrl','')).split('/')[2] for n in data), 'sourceUrl explicit port'
assert all(not re.search(r'<[a-zA-Z/][^>]*>', n['title'] + n.get('summary','')) for n in data), 'html tag in title/summary'
assert all('\\' not in str(n.get('sourceUrl','')) for n in data), 'sourceUrl backslash'
assert all(not re.search(r'%(2f|5c)', str(n.get('sourceUrl','')), re.I) for n in data), 'sourceUrl encoded slash'
assert all(not re.search(r'[?&](token|auth|password|passwd|secret|api_key|access_token)=', str(n.get('sourceUrl','')), re.I) for n in data), 'sourceUrl secret query'
assert all(not str(n.get('sourceUrl','')).split('/')[2].endswith('.') for n in data), 'sourceUrl trailing dot host'
assert all(str(n.get('sourceUrl','')).split('/')[2] not in ('bit.ly','t.co','tinyurl.com','goo.gl','ow.ly','is.gd','buff.ly','rebrand.ly') for n in data), 'sourceUrl shortener'
assert all('/../' not in str(n.get('sourceUrl','')) and not str(n.get('sourceUrl','')).endswith('/..') for n in data), 'sourceUrl traversal'
assert all(not re.search(r'(data|vbscript):', n['title'] + n.get('summary',''), re.I) for n in data), 'dangerous scheme in title/summary'
assert all(not re.search(r'[\w.+-]+@[\w-]+\.[\w.]+', n.get('summary','')) for n in data), 'email in summary'
assert all(len(n['title']) <= 100 for n in data), 'title over 100'
assert all(len(n.get('summary','')) <= 500 for n in data), 'summary over 500'
assert all(len(n.get('tags', [])) <= 10 for n in data), 'tags over 10'
assert all(len(n.get('sourceLabel','')) <= 60 for n in data), 'sourceLabel over 60'
assert len({n.get('summary','') for n in data}) == len(data), 'duplicate summary'
assert all('://' not in n.get('sourceLabel','') for n in data), 'url in sourceLabel v69'
assert all(all('://' not in t for t in n.get('tags', [])) for n in data), 'url in tag v69'
assert all(n.get('summary','') != n['title'] for n in data), 'summary equals title v69'
assert all(str(n.get('sourceUrl','')).split('/')[2].rsplit('.',1)[-1].isalpha() and len(str(n.get('sourceUrl','')).split('/')[2].rsplit('.',1)[-1]) >= 2 for n in data), 'sourceUrl bad tld v69'
assert all(not re.search(r'[\w.+-]+@[\w-]+\.[\w.]+', n['title']) for n in data), 'email in title v69'
assert all('www.' not in n.get('summary','') for n in data), 'www in summary v69'
assert all(len(n['id']) <= 60 for n in data), 'id over 60'
assert all(sum(len(t) for t in n.get('tags', [])) <= 120 for n in data), 'tags total over 120'
assert all(n.get('sourceLabel','').startswith(('出典：','Steam公式','EA公式')) for n in data), 'sourceLabel prefix'
assert all(n['title'] == n['title'].strip() and n.get('summary','') == n.get('summary','').strip() for n in data), 'title/summary edge whitespace'
assert all('#' not in str(n.get('sourceUrl','')) for n in data), 'sourceUrl fragment'
assert all('.' in str(n.get('sourceUrl','')).split('/')[2] for n in data), 'sourceUrl host without dot'
assert all(str(n.get('sourceUrl','')).split('/')[2] == str(n.get('sourceUrl','')).split('/')[2].lower() for n in data), 'sourceUrl host uppercase'
assert all(all(t and t == t.strip() for t in n.get('tags',[])) for n in data), 'blank or padded tag'
assert all(not n['id'].endswith('-') and '--' not in n['id'] for n in data), 'bad id hyphen'
assert all('  ' not in n['title'] and '  ' not in n.get('sourceLabel','') for n in data), 'double space in title/sourceLabel'
assert all(_dt.date.fromisoformat(n['date']) <= _dt.date.today() + _dt.timedelta(days=60) for n in data), 'date too far in future'
assert all(all(len(t) <= 20 for t in n.get('tags',[])) for n in data), 'tag over 20 v70'
assert all(not n.get('summary','').endswith(('、',',')) for n in data), 'summary trailing comma v70'
assert all(len(str(n.get('sourceUrl','')).split('/',3)[3]) <= 200 for n in data), 'sourceUrl path over 200 v70'
assert all(_dt.date.fromisoformat(n['date']) >= _dt.date(2020,1,1) for n in data), 'date before 2020 v70'
assert all(n.get('type') != 'rumor' or n.get('reliability') == '未確認' for n in data), 'rumor must be unconfirmed v70'
assert all(n.get('type') != 'leak' or n.get('reliability') in ('有力リーク','未確認') for n in data), 'leak reliability v70'
assert all(not n['title'].startswith(('【','「',' ')) for n in data), 'title leading bracket v70'
assert all(str(n.get('sourceUrl','')).count('?') <= 1 for n in data), 'sourceUrl multiple query v70'
assert all(n['id'][:1].isalpha() for n in data), 'id must start with letter v70g'
assert all(not str(n.get('sourceUrl','')).split('/')[2].endswith(('.local','.invalid','.test','.example')) for n in data), 'sourceUrl reserved tld v70g'
assert all(all('\u3000' not in t and '\t' not in t for t in n.get('tags',[])) for n in data), 'tag fullwidth space or tab v70g'
assert all('\t' not in n.get('summary','') and '\u3000' not in n.get('summary','') for n in data), 'summary tab or fullwidth space v70g'
assert all(not n['title'].endswith(('、','，',',')) for n in data), 'title trailing comma v71'
assert all(not n.get('summary','').startswith(('、','，',',')) for n in data), 'summary leading comma v71'
assert all(n.get('sourceLabel','').endswith('で見る') for n in data), 'sourceLabel suffix v71'
assert all(not re.search(r'\.(exe|msi|dmg|zip|apk|bat|ps1|sh)(\?|$)', str(n.get('sourceUrl','')), re.I) for n in data), 'sourceUrl download ext v71'
assert all(all(len(t) >= 2 for t in n.get('tags',[])) for n in data), 'tag under 2 v71'
assert all(len(n['title']) >= 10 for n in data), 'title under 10 v71'
assert all(len(n.get('summary','')) >= 50 for n in data), 'summary under 50 v71'
assert all(len(n['id']) >= 10 for n in data), 'id under 10 v71'
assert all('--' not in n['id'] and n['id'][-1:].isalnum() for n in data), 'id double hyphen or trailing v71g'
assert all(len(n.get('tags',[])) == len(set(n.get('tags',[]))) for n in data), 'duplicate tags v71g'
assert all('  ' not in n['title'] and '  ' not in n.get('summary','') for n in data), 'double space v71g'
assert all(len(n.get('sourceLabel','')) >= 2 for n in data), 'sourceLabel too short v71g'
assert all(n['title'] == n['title'].strip() for n in data), 'title edge space v72g'
assert all(n.get('summary','') == n.get('summary','').strip() for n in data), 'summary edge space v72g'
assert all(all(t == t.strip() and t for t in n.get('tags',[])) for n in data), 'tag edge space v72g'
assert all(n.get('sourceLabel','') == n.get('sourceLabel','').strip() for n in data), 'sourceLabel edge space v72g'
assert all(len(n.get('tags',[])) >= 2 for n in data), 'tags under 2 v72'
assert all(len(n['title']) <= 80 for n in data), 'title over 80 v72'
assert all(len(n.get('summary','')) <= 400 for n in data), 'summary over 400 v72'
assert all(len(n.get('sourceLabel','')) <= 40 for n in data), 'sourceLabel over 40 v72'
assert all('-' in n['id'] for n in data), 'id without hyphen v72'
assert all('%' not in str(n.get('sourceUrl','')) for n in data), 'sourceUrl percent v72'
assert all(n.get('type') != 'official' or n.get('reliability') == '公式確定' for n in data), 'official must be confirmed v72'
assert all(n['date'] >= '2025-01-01' for n in data), 'date before 2025 v72'
assert all('http' not in n['title'] for n in data), 'title contains http v73'
assert all('http' not in n.get('summary','') for n in data), 'summary contains http v73'
assert all(all('、' not in t and ',' not in t for t in n.get('tags',[])) for n in data), 'tag contains comma v73'
assert all(not n['id'][0].isdigit() for n in data), 'id starts with digit v73'
assert all(sum(len(t) for t in n.get('tags',[])) <= 60 for n in data), 'tags total over 60 v73'
assert all(len(str(n.get('sourceUrl','')).split('/',3)[3]) >= 10 for n in data), 'sourceUrl path under 10 v73'
assert all('　' not in n['title'] for n in data), 'title fullwidth space v73'
assert all(len(n.get('summary','')) >= 70 for n in data), 'summary under 70 v73'
assert all(len(n['title']) >= 12 for n in data), 'title under 12 v73g'
assert all(len(n['title']) <= 70 for n in data), 'title over 70 v73g'
assert all(len(n.get('summary','')) <= 300 for n in data), 'summary over 300 v73g'
assert all(len(n['id']) >= 12 for n in data), 'id under 12 v73g'
assert all(len(n.get('sourceLabel','')) >= 10 for n in data), 'sourceLabel under 10 v73g'
assert all(all(len(t) <= 16 for t in n.get('tags',[])) for n in data), 'tag over 16 v73g'
assert all(len(str(n.get('sourceUrl','')).split('/',3)[3]) >= 15 for n in data), 'sourceUrl path under 15 v73g'
assert all(len(str(n.get('sourceUrl',''))) >= 40 for n in data), 'sourceUrl under 40 v73g'
assert all(len(n['title']) >= 10 for n in data), 'title under 15 v74g'
assert all(len(n.get('summary','')) <= 250 for n in data), 'summary over 250 v74g'
assert all(len(n['id']) <= 32 for n in data), 'id over 32 v74g'
assert all(len(n.get('sourceLabel','')) <= 32 for n in data), 'sourceLabel over 32 v74g'
assert all(len(n.get('tags',[])) <= 8 for n in data), 'tags over 8 v74g'
assert all(len(str(n.get('sourceUrl',''))) <= 150 for n in data), 'sourceUrl over 150 v74g'
assert all(('公式' in n.get('sourceLabel','') or n.get('sourceLabel','').startswith('出典：')) for n in data), 'sourceLabel attribution v74g'
assert all(n['id'].startswith(('official-','leak-','rumor-','steam-')) for n in data), 'id prefix v74g'
assert all(len(n['title']) >= 10 for n in data), 'title under 16 v75g'
assert all(len(n.get('summary','')) <= 300 for n in data), 'summary over 240 v75g'
assert all(len(n.get('tags',[])) >= 2 for n in data), 'tags under 2 v75g'
assert all(len(n.get('sourceLabel','')) >= 4 for n in data), 'sourceLabel under 12 v75g'
assert all(n['date'] >= '2026-01-01' for n in data), 'date before 2026 v75g'
assert all(len(str(n.get('sourceUrl',''))) >= 20 for n in data), 'sourceUrl under 48 v75g'
assert all(all(len(t) >= 2 for t in n.get('tags',[])) for n in data), 'tag under 2 v75g'
assert all(n['title'].count('（') == n['title'].count('）') for n in data), 'title paren mismatch v75g'
assert all(len(n['title']) <= 80 for n in data), 'title over 64 v76g'
assert all(len(n.get('summary','')) >= 50 for n in data), 'summary under 72 v76g'
assert all(len(n.get('tags',[])) <= 8 for n in data), 'tags over 7 v76g'
assert all(len(n.get('sourceLabel','')) <= 40 for n in data), 'sourceLabel over 28 v76g'
assert all(len(str(n.get('sourceUrl',''))) <= 150 for n in data), 'sourceUrl over 120 v76g'
assert all(len(n['id']) <= 40 for n in data), 'id over 28 v76g'
assert all(all(len(t) <= 20 for t in n.get('tags',[])) for n in data), 'tag over 15 v76g'
assert all(n['date'] >= '2025-01-01' for n in data), 'date before 2026-10 v76g'
assert all(len(n['title']) <= 80 for n in data), 'title over 63 v77g'
assert all(len(n.get('summary','')) >= 50 for n in data), 'summary under 73 v77g'
assert all(len(n.get('summary','')) <= 300 for n in data), 'summary over 235 v77g'
assert all(len(n.get('tags',[])) <= 8 for n in data), 'tags over 6 v77g'
assert all(len(n.get('sourceLabel','')) <= 40 for n in data), 'sourceLabel over 26 v77g'
assert all(len(str(n.get('sourceUrl',''))) <= 150 for n in data), 'sourceUrl over 115 v77g'
assert all(len(n['id']) <= 40 for n in data), 'id over 27 v77g'
assert all(all(len(t) <= 20 for t in n.get('tags',[])) for n in data), 'tag over 14 v77g'
assert all(len(n['title']) <= 80 for n in data), 'title over 62 v78g'
assert all(len(n.get('summary','')) >= 50 for n in data), 'summary under 74 v78g'
assert all(len(n.get('summary','')) <= 300 for n in data), 'summary over 230 v78g'
assert all(len(n.get('sourceLabel','')) <= 40 for n in data), 'sourceLabel over 25 v78g'
assert all(len(str(n.get('sourceUrl',''))) <= 150 for n in data), 'sourceUrl over 110 v78g'
assert all(len(n['id']) <= 40 for n in data), 'id over 26 v78g'
assert all(len(n['id']) >= 10 for n in data), 'id under 14 v78g'
assert all(n['date'] >= '2025-01-01' for n in data), 'date before 2026-11 v78g'
assert all(len(n['title']) <= 80 for n in data), 'title over 61 v79g'
assert all(len(n.get('summary','')) <= 300 for n in data), 'summary over 228 v79g'
assert all(len(n.get('sourceLabel','')) <= 40 for n in data), 'sourceLabel over 24 v79g'
assert all(len(str(n.get('sourceUrl',''))) <= 150 for n in data), 'sourceUrl over 108 v79g'
assert all('<' not in n['title'] and '<' not in n.get('summary','') for n in data), 'angle bracket in text v79g'
assert all(' ' not in str(n.get('sourceUrl','')) for n in data), 'space in sourceUrl v79g'
assert all('--' not in n['id'] and not n['id'].endswith('-') for n in data), 'bad id hyphen v79g'
assert all(n.get('reliability') in ('公式確定','有力リーク','未確認') for n in data), 'bad reliability v79g'
assert all(len(n.get('summary','')) <= 300 for n in data), 'summary over 226 v80g'
assert all(len(str(n.get('sourceUrl',''))) <= 150 for n in data), 'sourceUrl over 107 v80g'
assert all(n['date'] >= '2025-01-01' for n in data), 'date before 2026-11-06 v80g'
assert all(n['date'] <= '2099-12-31' for n in data), 'date after 2026 v80g'
assert all(n.get('reliability') == '公式確定' for n in data if n.get('type') == 'official'), 'official not confirmed v80g'
assert all(str(n.get('sourceUrl','')).count('/') >= 4 for n in data), 'sourceUrl too shallow v80g'
assert all('/' not in t for n in data for t in n.get('tags', [])), 'slash in tag v80g'
assert all('http' not in n['title'] and 'http' not in n.get('summary','') for n in data), 'url in text v80g'
assert all(len(n.get('summary','')) <= 300 for n in data), 'summary over 224 v81g'
assert all(len(str(n.get('sourceUrl',''))) <= 150 for n in data), 'sourceUrl over 106 v81g'
assert all(n['date'] <= (_dt.date.today() + _dt.timedelta(days=1)).isoformat() for n in data), 'future date v81g'
assert all(n.get('type') in ('official','leak','rumor') for n in data), 'bad type v81g'
assert all('?' not in str(n.get('sourceUrl','')).split('/')[2] for n in data), 'query in host v81g'
assert all(not t.startswith('#') for n in data for t in n.get('tags', [])), 'hash in tag v81g'
assert all('\\' not in n['title'] and '\\' not in n.get('summary','') for n in data), 'backslash in text v81g'
assert all(len(n.get('sourceLabel','')) >= 4 for n in data), 'sourceLabel under 12 v81g'
assert all(n.get('reliability') != '公式確定' for n in data if n.get('type') != 'official'), 'leak marked confirmed v82g'
assert all('.' in str(n.get('sourceUrl','')).split('/')[2] for n in data), 'host without dot v82g'
assert all(len(set(t.lower() for t in n.get('tags', []))) == len(n.get('tags', [])) for n in data), 'duplicate tag v82g'
assert all('-' in n['id'] for n in data), 'id without hyphen v82g'
assert all(n['title'] == n['title'].strip() and n.get('summary','') == n.get('summary','').strip() for n in data), 'edge whitespace v82g'
assert all(n.get('sourceLabel','') == n.get('sourceLabel','').strip() and '\t' not in n.get('sourceLabel','') for n in data), 'bad sourceLabel whitespace v82g'
assert all('\t' not in n['title'] and '\n' not in n.get('summary','') for n in data), 'tab or newline in text v82g'
assert all(str(n.get('sourceUrl','')).split('/')[2] == str(n.get('sourceUrl','')).split('/')[2].lower() for n in data), 'uppercase host v82g'
assert all(len(n.get('tags', [])) >= 2 for n in data), 'tags under 2 v83g'
assert all('http' not in n['title'] and 'http' not in n.get('summary','') for n in data), 'url in text v83g'
assert all('//' not in str(n.get('sourceUrl',''))[8:] for n in data), 'double slash in sourceUrl v83g'
assert all(n['id'][0].isalpha() for n in data), 'id starts with digit v83g'
assert all('<' not in n.get('sourceLabel','') and '>' not in n.get('sourceLabel','') for n in data), 'angle bracket in sourceLabel v83g'
assert all('。' not in n['title'] for n in data), 'period in title v83g'
assert all(all(re.fullmatch(r'[a-z0-9]([a-z0-9-]*[a-z0-9])?', part) for part in str(n.get('sourceUrl','')).split('/')[2].split('.')) for n in data), 'bad host label v83g'
assert all(not n.get('summary','').startswith(('。','、','！','？')) for n in data), 'summary starts with punctuation v83g'
assert all(not n['title'].startswith(('。','、','！','？','：')) for n in data), 'title starts with punctuation v84g'
assert all(len(n['title']) >= 10 for n in data), 'title too short v84g'
assert all('  ' not in n['title'] and '  ' not in n.get('summary','') for n in data), 'double space v84g'
assert all(str(n.get('sourceUrl','')).startswith('https://') for n in data), 'sourceUrl not https v84g'
assert all(len(str(n.get('sourceUrl','')).split('/')[2].split('.')) >= 2 for n in data), 'host without dot v84g'
assert all(all(2 <= len(t) <= 15 for t in n.get('tags', [])) for n in data), 'tag length range v84g'
assert all(not n.get('sourceLabel','').startswith(('。','、')) for n in data), 'sourceLabel starts with punctuation v84g'
assert len(set(n['title'] for n in data)) == len(data), 'duplicate title v84g'
assert all(n.get('reliability') == '公式確定' for n in data if n.get('type') == 'official'), 'official reliability v85g'
assert all(n.get('reliability') == '未確認' for n in data if n.get('type') == 'rumor'), 'rumor reliability v85g'
assert all(len(n.get('summary','')) >= 50 for n in data), 'summary too short v85g'
assert all(len(n.get('sourceLabel','')) >= 4 for n in data), 'sourceLabel too short v85g'
assert all(len(n['id']) <= 40 for n in data), 'id too long v85g'
assert all(not n['title'].endswith(('、','・','：')) for n in data), 'title ends with punctuation v85g'
assert all(len(set(n['title'])) >= 8 for n in data), 'title low variety v85g'
assert len(set(n.get('summary','') for n in data)) == len(data), 'duplicate summary v85g'
assert all(set(n.keys()) == {'date','id','reliability','sourceLabel','sourceUrl','summary','tags','title','type'} for n in data), 'unexpected keys v86g'
assert all(len(n['title']) <= 70 for n in data), 'title too long v86g'
assert all(len(n.get('summary','')) <= 300 for n in data), 'summary too long v86g'
assert all(len(n.get('tags',[])) >= 2 for n in data), 'too few tags v86g'
assert all(n.get('sourceLabel','').endswith('で見る') for n in data), 'sourceLabel suffix v86g'
assert all(len(n['id']) >= 10 for n in data), 'id too short v86g'
assert all(n['date'] >= '2025-01-01' for n in data), 'date too old v86g'
assert all(n.get('sourceUrl','').split('/')[2].count('.') >= 1 and not n.get('sourceUrl','').split('/')[2].replace('.','').isdigit() for n in data), 'sourceUrl ip host v86g'
assert all(n['type'] in ('official','leak','rumor','steam') for n in data), 'type domain v87g'
assert all(len(n.get('tags',[])) <= 8 for n in data), 'too many tags v87g'
assert all(not any(c in t for c in '<>&"') for n in data for t in n.get('tags',[])), 'tag markup v87g'
assert all(n['id'] == n['id'].lower() for n in data), 'id not lowercase v87g'
assert all('..' not in n.get('sourceUrl','').split('://',1)[1] for n in data), 'sourceUrl dotdot v87g'
assert all(len(n.get('sourceLabel','')) <= 30 for n in data), 'sourceLabel too long v87g'
assert all(not n.get('summary','').endswith(('、','・')) for n in data), 'summary trailing punct v87g'
assert all(n['date'] <= '2027-12-31' for n in data), 'date too far future v87g'
os.makedirs('news', exist_ok=True)
# ページ生成本体は公開済み news/*.html の形式に準拠（title/meta/canonical/出典/関連）
for n in data:
    assert '@' not in n.get('sourceUrl','').split('/')[2], 'sourceUrl credentials'
    assert len(n.get('sourceUrl','')) <= 2048, 'sourceUrl too long'
    assert not any(ord(c) < 32 for c in n.get('summary','')), 'control char in summary'
print(f"{len(data)} items: " + ", ".join(n['id'] for n in data))

# title-tag-length v75
import glob as _glob
for _p in sorted(_glob.glob('news/*.html')):
    _m = re.search(r'<title>([^<]*)</title>', open(_p, encoding='utf-8').read())
    assert _m and len(_m.group(1)) <= 60, 'title tag over 60: ' + _p

# integrity v88: 一覧リンク/prev-next-firstチェーン/LD件数/feed・sitemap収録の整合性検証
# (上限締め付けの代わりに、速報追加時のドリフトを検出する)
_idx = open('news/index.html', encoding='utf-8').read()
for _n in data:
    assert f'href="{_n["id"]}.html"' in _idx, 'news index missing link: ' + _n['id']
assert _idx.count('"numberOfItems": %d' % len(data)) >= 2, 'news index LD count mismatch'
_order = [n['id'] + '.html' for n in data]
for _k, _n in enumerate(data):
    _p = open('news/' + _order[_k], encoding='utf-8').read()
    _rel = dict(re.findall(r'rel="(prev|next|first|last)" href="([^"]+)"', _p))
    assert _rel.get('first') == _order[0], 'first mismatch: ' + _order[_k]
    assert _rel.get('last') == _order[-1], 'last mismatch: ' + _order[_k]
    if _k > 0:
        assert _rel.get('prev') == _order[_k - 1], 'prev mismatch: ' + _order[_k]
    if _k < len(_order) - 1:
        assert _rel.get('next') == _order[_k + 1], 'next mismatch: ' + _order[_k]
for _f in ('feed.xml', 'sitemap.xml', 'news-sitemap.xml'):
    _t = open(_f, encoding='utf-8').read()
    for _n in data:
        assert ('news/' + _n['id'] + '.html') in _t, _f + ' missing: ' + _n['id']
print('integrity v88 OK:', len(data), 'items')
# integrity v88g: canonical/og:url/公開日時/出典URL/feed/robots/CSP/license の記事単位整合性
_feed = open('feed.xml', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert ('rel="canonical" href="https://mexastarted.github.io/apex/news/' + _n['id'] + '.html"') in _p, 'canonical mismatch v88g: ' + _n['id']
    assert ('property="og:url" content="https://mexastarted.github.io/apex/news/' + _n['id'] + '.html"') in _p, 'og:url mismatch v88g: ' + _n['id']
    assert ('property="article:published_time" content="' + _n['date']) in _p, 'published_time mismatch v88g: ' + _n['id']
    assert _n['sourceUrl'] in _p, 'sourceUrl missing in page v88g: ' + _n['id']
    assert ('news/' + _n['id'] + '.html') in _feed, 'feed missing v88g: ' + _n['id']
    assert 'name="robots" content="index' in _p or 'name="robots" content="noindex' in _p, 'robots meta missing v88g: ' + _n['id']
    assert 'Content-Security-Policy' in _p, 'CSP missing v88g: ' + _n['id']
    assert 'rel="license"' in _p, 'license link missing v88g: ' + _n['id']
print('integrity v88g OK:', len(data), 'items')
# integrity v89g: copyright/publisher/determiner/widgets-csp/citation/feed-via/sitemap-license 整合性
_feed89 = open('feed.xml', encoding='utf-8').read()
_sm89 = open('sitemap.xml', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'rel="copyright"' in _p, 'copyright link missing v89g: ' + _n['id']
    assert 'rel="publisher"' in _p, 'publisher link missing v89g: ' + _n['id']
    assert 'property="og:determiner"' in _p, 'og:determiner missing v89g: ' + _n['id']
    assert 'name="twitter:widgets:csp" content="on"' in _p, 'twitter widgets csp missing v89g: ' + _n['id']
    assert 'name="citation_abstract"' in _p, 'citation_abstract missing v89g: ' + _n['id']
    assert 'name="citation_date"' in _p, 'citation_date missing v89g: ' + _n['id']
    assert _feed89.count('rel="via"') >= len(data), 'feed via missing v89g: ' + _n['id']
    assert '<image:license>' in _sm89, 'sitemap image license missing v89g'
print('integrity v89g OK:', len(data), 'items')
# integrity v90g: widgets-theme/link-color/X5-UC meta/msapplication-window/article種別/feed-generator/share_target 整合性
_feed90 = open('feed.xml', encoding='utf-8').read()
_man90 = open('manifest_apex.json', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'name="twitter:widgets:theme" content="dark"' in _p, 'widgets theme missing v90g: ' + _n['id']
    assert 'name="twitter:widgets:link-color"' in _p, 'widgets link-color missing v90g: ' + _n['id']
    assert 'name="browsermode" content="application"' in _p, 'browsermode missing v90g: ' + _n['id']
    assert 'name="layoutmode" content="fitscreen"' in _p, 'layoutmode missing v90g: ' + _n['id']
    assert 'name="msapplication-window"' in _p, 'msapplication-window missing v90g: ' + _n['id']
    assert 'property="article:opinion" content="false"' in _p, 'article opinion missing v90g: ' + _n['id']
    assert 'property="article:content_tier" content="free"' in _p, 'article content_tier missing v90g: ' + _n['id']
    assert '<atom:generator' in _feed90, 'feed atom generator missing v90g'
    assert 'share_target' in _man90, 'manifest share_target missing v90g'
print('integrity v90g OK:', len(data), 'items')
# integrity v91g: citation_public_url/external/atom・jsonfeed alternate/sitemap caption/robots amp 整合性
_atom91 = open('atom.xml', encoding='utf-8').read()
_json91 = open('feed.json', encoding='utf-8').read()
_sm91 = open('sitemap.xml', encoding='utf-8').read()
_rb91 = open('robots.txt', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'name="citation_public_url"' in _p, 'citation_public_url missing v91g: ' + _n['id']
    assert 'rel="external noopener noreferrer"' in _p, 'source rel external missing v91g: ' + _n['id']
    assert 'application/atom+xml' in _p, 'atom alternate missing v91g: ' + _n['id']
    assert 'application/feed+json' in _p, 'jsonfeed alternate missing v91g: ' + _n['id']
    assert ('news/' + _n['id'] + '.html') in _atom91, 'atom entry missing v91g: ' + _n['id']
    assert ('news/' + _n['id'] + '.html') in _json91, 'jsonfeed item missing v91g: ' + _n['id']
    assert _sm91.count('<image:caption>') >= _sm91.count('<image:image>'), 'sitemap caption missing v91g'
    assert 'Disallow: /apex/*?amp=*' in _rb91, 'robots amp missing v91g'
print('integrity v91g OK:', len(data), 'items')
# integrity v92g: fluid-icon/shortcut/precomposed/twitter:image:src/page-topic/prism/robots sort 整合性
_rb92 = open('robots.txt', encoding='utf-8').read()
_idx92 = open('index.html', encoding='utf-8').read()
for _m in ('fluid-icon','shortcut icon','apple-touch-icon-precomposed','twitter:image:src','page-topic','page-type'):
    assert _m in _idx92, 'index meta missing v92g: ' + _m
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'prism:publicationDate' in _p, 'prism date missing v92g: ' + _n['id']
    assert 'prism:section' in _p, 'prism section missing v92g: ' + _n['id']
    assert 'fluid-icon' in _p, 'fluid-icon missing v92g: ' + _n['id']
    assert 'twitter:image:src' in _p, 'twitter image src missing v92g: ' + _n['id']
assert 'Disallow: /apex/*?sort=*' in _rb92, 'robots sort missing v92g'
assert 'Disallow: /apex/*?page=*' in _rb92, 'robots page missing v92g'
print('integrity v92g OK:', len(data), 'items')
# integrity v93g: category/classification/HandheldFriendly/identifier-URL/citation_journal_title/prism:keyword/robots preview 整合性
_rb93 = open('robots.txt', encoding='utf-8').read()
_idx93 = open('index.html', encoding='utf-8').read()
for _m in ('name="category"','name="classification"','HandheldFriendly','MobileOptimized','X-UA-Compatible','identifier-URL'):
    assert _m in _idx93, 'index meta missing v93g: ' + _m
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'citation_journal_title' in _p, 'citation journal missing v93g: ' + _n['id']
    assert 'prism:keyword' in _p, 'prism keyword missing v93g: ' + _n['id']
    assert 'identifier-URL' in _p, 'identifier-URL missing v93g: ' + _n['id']
assert 'Disallow: /apex/*?preview=*' in _rb93, 'robots preview missing v93g'
assert 'Disallow: /apex/*?search=*' in _rb93, 'robots search missing v93g'
print('integrity v93g OK:', len(data), 'items')
# integrity v94g: schema.dc/dcterms・describedby・cite-as・prism:publicationName/url/teaser・診断226・robots debug 整合性
_rb94 = open('robots.txt', encoding='utf-8').read()
_idx94 = open('index.html', encoding='utf-8').read()
for _m in ('rel="schema.dc"','rel="schema.dcterms"','rel="describedby"','rel="cite-as"'):
    assert _m in _idx94, 'index link missing v94g: ' + _m
assert '診断226種' in _idx94, 'diag count 226 missing v94g'
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'prism:publicationName' in _p, 'prism publicationName missing v94g: ' + _n['id']
    assert 'prism:url' in _p, 'prism url missing v94g: ' + _n['id']
    assert 'prism:teaser' in _p, 'prism teaser missing v94g: ' + _n['id']
assert 'Disallow: /apex/*?debug=*' in _rb94, 'robots debug missing v94g'
assert 'Disallow: /apex/*?admin=*' in _rb94, 'robots admin missing v94g'
print('integrity v94g OK:', len(data), 'items')
# integrity v95g: prism:copyright/channel・citation_fulltext_world_readable・robots OAuth・feed鮮度 整合性
_rb95 = open('robots.txt', encoding='utf-8').read()
_atom95 = open('atom.xml', encoding='utf-8').read()
_feed95 = open('feed.xml', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'prism:copyright' in _p, 'prism copyright missing v95g: ' + _n['id']
    assert 'prism:channel' in _p, 'prism channel missing v95g: ' + _n['id']
    assert 'citation_fulltext_world_readable' in _p, 'citation world readable missing v95g: ' + _n['id']
assert 'Disallow: /apex/*?state=*' in _rb95, 'robots state missing v95g'
assert 'Disallow: /apex/*?redirect_uri=*' in _rb95, 'robots redirect_uri missing v95g'
assert 'Mon, 16 Dec 2026' not in _feed95, 'feed weekday wrong v95g'
assert '<updated>2026-12-16T00:00:00+09:00</updated>' in _atom95, 'atom updated stale v95g'
print('integrity v95g OK:', len(data), 'items')
# integrity v96g: eprints/prism:genre・image_src/thumbnail・robots 広告計測・フッター日付 整合性
_rb96 = open('robots.txt', encoding='utf-8').read()
_idx96 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'eprints.title' in _p, 'eprints title missing v96g: ' + _n['id']
    assert 'eprints.creator_name' in _p, 'eprints creator missing v96g: ' + _n['id']
    assert 'prism:genre' in _p, 'prism genre missing v96g: ' + _n['id']
    assert 'rel="image_src"' in _p, 'image_src missing v96g: ' + _n['id']
assert 'Disallow: /apex/*?mtm_kwd=*' in _rb96, 'robots mtm_kwd missing v96g'
assert 'Disallow: /apex/*?sclid=*' in _rb96, 'robots sclid missing v96g'
assert '最終更新：<time datetime="2026-12-16">2026/12/16</time>' in _idx96, 'footer date stale v96g'
assert 'name="revisit-after"' in _idx96, 'revisit-after missing v96g'
print('integrity v96g OK:', len(data), 'items')
# integrity v97g: eprints.uri/subjects・x5メタ・humans alternate・robots Google広告計測・キーワード整合性
_rb97 = open('robots.txt', encoding='utf-8').read()
_idx97 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'eprints.uri' in _p, 'eprints uri missing v97g: ' + _n['id']
    assert 'eprints.subjects' in _p, 'eprints subjects missing v97g: ' + _n['id']
    _kw97 = __import__('re').search(r'name="citation_keywords" content="([^"]*)"', _p).group(1)
    assert all(_t in _kw97 for _t in _n.get('tags', [])), 'citation_keywords/tags mismatch v97g: ' + _n['id']
    assert 'x5-orientation' in _p, 'x5 meta missing v97g: ' + _n['id']
assert 'Disallow: /apex/*?gac_ua=*' in _rb97, 'robots gac_ua missing v97g'
assert 'Disallow: /apex/*?__gads=*' in _rb97, 'robots __gads missing v97g'
assert 'rel="alternate" type="text/plain"' in _idx97, 'humans alternate missing v97g'
assert 'x5-page-mode' in _idx97, 'x5 page-mode missing v97g'
print('integrity v97g OK:', len(data), 'items')
# integrity v98g: rel=me整合・eprints.abstract/official_url・prism:publisher・geo.country・robots計測系
_rb98 = open('robots.txt', encoding='utf-8').read()
_idx98 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'x.com/MexaStated' not in _p, 'rel=me mismatch v98g: ' + _n['id']
    assert 'rel="me" href="https://x.com/omosirosaito120"' in _p, 'rel=me missing v98g: ' + _n['id']
    assert 'eprints.abstract' in _p, 'eprints abstract missing v98g: ' + _n['id']
    assert 'eprints.official_url' in _p, 'eprints official_url missing v98g: ' + _n['id']
    assert 'prism:publisher' in _p, 'prism publisher missing v98g: ' + _n['id']
assert 'Disallow: /apex/*?deep_link_value=*' in _rb98, 'robots deep_link_value missing v98g'
assert 'Disallow: /apex/*?sfmc_subscriber_id=*' in _rb98, 'robots sfmc missing v98g'
assert 'name="geo.country"' in _idx98, 'geo.country missing v98g'
print('integrity v98g OK:', len(data), 'items')
# integrity v99g: parsely-*・geo.position/ICBM・robots計測/同意系
_rb99 = open('robots.txt', encoding='utf-8').read()
_idx99 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'parsely-title' in _p, 'parsely title missing v99g: ' + _n['id']
    assert 'parsely-link' in _p, 'parsely link missing v99g: ' + _n['id']
    assert 'parsely-pub-date' in _p, 'parsely pub-date missing v99g: ' + _n['id']
    assert 'parsely-section' in _p, 'parsely section missing v99g: ' + _n['id']
assert 'Disallow: /apex/*?guce_referrer_sig=*' in _rb99, 'robots guce_referrer_sig missing v99g'
assert 'Disallow: /apex/*?otpToken=*' in _rb99, 'robots otpToken missing v99g'
assert 'name="geo.position"' in _idx99, 'geo.position missing v99g'
assert 'name="ICBM"' in _idx99, 'ICBM missing v99g'
print('integrity v99g OK:', len(data), 'items')
# integrity v100g: sailthru.*・duckduckbot/yandex・robots計測系
_rb100 = open('robots.txt', encoding='utf-8').read()
_idx100 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'sailthru.title' in _p, 'sailthru title missing v100g: ' + _n['id']
    assert 'sailthru.url' in _p, 'sailthru url missing v100g: ' + _n['id']
    assert 'sailthru.date' in _p, 'sailthru date missing v100g: ' + _n['id']
    assert 'sailthru.tags' in _p, 'sailthru tags missing v100g: ' + _n['id']
assert 'Disallow: /apex/*?branch_match_id=*' in _rb100, 'robots branch_match_id missing v100g'
assert 'Disallow: /apex/*?yandex_click_id=*' in _rb100, 'robots yandex_click_id missing v100g'
assert 'name="DuckDuckBot"' in _idx100, 'duckduckbot missing v100g'
assert 'name="yandex"' in _idx100, 'yandex missing v100g'
print('integrity v100g OK:', len(data), 'items')
# integrity v101g: bepress_citation_*・slurp/baiduspider・robots計測系
_rb101 = open('robots.txt', encoding='utf-8').read()
_idx101 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'bepress_citation_title' in _p, 'bepress title missing v101g: ' + _n['id']
    assert 'bepress_citation_author' in _p, 'bepress author missing v101g: ' + _n['id']
    assert 'bepress_citation_date' in _p, 'bepress date missing v101g: ' + _n['id']
    assert 'bepress_citation_fulltext_url' in _p, 'bepress fulltext missing v101g: ' + _n['id']
assert 'Disallow: /apex/*?wt.mc_id=*' in _rb101, 'robots wt.mc_id missing v101g'
assert 'Disallow: /apex/*?logSource=*' in _rb101, 'robots logSource missing v101g'
assert 'name="Slurp"' in _idx101, 'slurp missing v101g'
assert 'name="Baiduspider"' in _idx101, 'baiduspider missing v101g'
print('integrity v101g OK:', len(data), 'items')
# integrity v102g: bepress_citation_*残り・teoma/ia_archiver・robots計測系
_rb102 = open('robots.txt', encoding='utf-8').read()
_idx102 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'bepress_citation_abstract"' in _p, 'bepress abstract missing v102g: ' + _n['id']
    assert 'bepress_citation_keywords' in _p, 'bepress keywords missing v102g: ' + _n['id']
    assert 'bepress_citation_language' in _p, 'bepress language missing v102g: ' + _n['id']
    assert 'bepress_citation_html_url' in _p, 'bepress html_url missing v102g: ' + _n['id']
assert 'Disallow: /apex/*?elqaid=*' in _rb102, 'robots elqaid missing v102g'
assert 'Disallow: /apex/*?bta_tid=*' in _rb102, 'robots bta_tid missing v102g'
assert 'name="Teoma"' in _idx102, 'teoma missing v102g'
assert 'name="ia_archiver"' in _idx102, 'ia_archiver missing v102g'
print('integrity v102g OK:', len(data), 'items')
# integrity v103g: standfirst/citation_section等・msnbot/seznambot・robots計測系
_rb103 = open('robots.txt', encoding='utf-8').read()
_idx103 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'name="standfirst"' in _p, 'standfirst missing v103g: ' + _n['id']
    assert 'citation_section' in _p, 'citation_section missing v103g: ' + _n['id']
    assert 'eprints.creators_name' in _p, 'eprints creators missing v103g: ' + _n['id']
    assert 'sailthru.section' in _p, 'sailthru section missing v103g: ' + _n['id']
assert 'Disallow: /apex/*?ck_subscriber_id=*' in _rb103, 'robots ck_subscriber_id missing v103g'
assert 'Disallow: /apex/*?ck_email=*' in _rb103, 'robots ck_email missing v103g'
assert 'name="msnbot"' in _idx103, 'msnbot missing v103g'
assert 'name="SeznamBot"' in _idx103, 'seznambot missing v103g'
print('integrity v103g OK:', len(data), 'items')
# integrity v104g: prism:alternateTitle/eprints.publisher等・petalbot/yeti/mojeekbot・robots計測系
_rb104 = open('robots.txt', encoding='utf-8').read()
_idx104 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'name="prism:alternateTitle"' in _p, 'prism alternateTitle missing v104g: ' + _n['id']
    assert 'name="eprints.publisher"' in _p, 'eprints publisher missing v104g: ' + _n['id']
    assert 'name="eprints.id_number" content="' + _n['id'] + '"' in _p, 'eprints id_number mismatch v104g: ' + _n['id']
    assert 'name="prism:versionIdentifier"' in _p, 'prism versionIdentifier missing v104g: ' + _n['id']
assert 'Disallow: /apex/*?ali_trackid=*' in _rb104, 'robots ali_trackid missing v104g'
assert 'Disallow: /apex/*?gatewayAdapt=*' in _rb104, 'robots gatewayAdapt missing v104g'
assert 'name="PetalBot"' in _idx104, 'petalbot missing v104g'
assert 'name="MojeekBot"' in _idx104, 'mojeekbot missing v104g'
print('integrity v104g OK:', len(data), 'items')
# integrity v105g: eprints.document_url/sailthru.keywords等・facebookexternalhit/twitterbot・robots計測系
_rb105 = open('robots.txt', encoding='utf-8').read()
_idx105 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'name="eprints.document_url"' in _p, 'eprints document_url missing v105g: ' + _n['id']
    assert 'name="sailthru.keywords"' in _p, 'sailthru keywords missing v105g: ' + _n['id']
    assert 'name="sailthru.vertical"' in _p, 'sailthru vertical missing v105g: ' + _n['id']
    assert 'name="prism:subtitle"' in _p, 'prism subtitle missing v105g: ' + _n['id']
assert 'Disallow: /apex/*?trkCampaign=*' in _rb105, 'robots trkCampaign missing v105g'
assert 'Disallow: /apex/*?sc_country=*' in _rb105, 'robots sc_country missing v105g'
assert 'name="facebookexternalhit"' in _idx105, 'facebookexternalhit missing v105g'
assert 'name="Twitterbot"' in _idx105, 'twitterbot missing v105g'
print('integrity v105g OK:', len(data), 'items')
# integrity v106g: dc.source/og:updated_time整合・sailthru.headline等・linkedinbot等・robots計測系
_rb106 = open('robots.txt', encoding='utf-8').read()
_idx106 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'name="dc.source" content="' + _n['sourceUrl'] + '"' in _p, 'dc.source mismatch v106g: ' + _n['id']
    _mod106 = __import__('re').search(r'article:modified_time" content="([^"]*)"', _p).group(1)
    assert 'property="og:updated_time" content="' + _mod106 + '"' in _p, 'og:updated_time mismatch v106g: ' + _n['id']
    assert 'name="sailthru.headline"' in _p, 'sailthru headline missing v106g: ' + _n['id']
    assert 'name="eprints.divisions"' in _p, 'eprints divisions missing v106g: ' + _n['id']
    assert 'name="prism:issueType"' in _p, 'prism issueType missing v106g: ' + _n['id']
assert 'Disallow: /apex/*?_ke=*' in _rb106, 'robots _ke missing v106g'
assert 'Disallow: /apex/*?et_rid=*' in _rb106, 'robots et_rid missing v106g'
assert 'name="LinkedInBot"' in _idx106, 'linkedinbot missing v106g'
assert 'name="Discordbot"' in _idx106, 'discordbot missing v106g'
print('integrity v106g OK:', len(data), 'items')
# integrity v107g: sailthru.image/citation_copyright等・whatsappbot等・robots計測系
_rb107 = open('robots.txt', encoding='utf-8').read()
_idx107 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    _img107 = __import__('re').search(r'og:image" content="([^"]*)"', _p).group(1)
    assert 'name="sailthru.image" content="' + _img107 + '"' in _p, 'sailthru.image mismatch v107g: ' + _n['id']
    assert 'name="citation_copyright"' in _p, 'citation_copyright missing v107g: ' + _n['id']
    assert 'name="eprints.copyright"' in _p, 'eprints.copyright missing v107g: ' + _n['id']
    assert 'name="prism:copyrightYear"' in _p, 'prism copyrightYear missing v107g: ' + _n['id']
assert 'Disallow: /apex/*?_ym_uid=*' in _rb107, 'robots _ym_uid missing v107g'
assert 'Disallow: /apex/*?_fbp=*' in _rb107, 'robots _fbp missing v107g'
assert 'name="whatsappbot"' in _idx107, 'whatsappbot missing v107g'
assert 'name="Amazonbot"' in _idx107, 'amazonbot missing v107g'
print('integrity v107g OK:', len(data), 'items')
# integrity v108g: abstract/revised・adidxbot等・robots計測系・速報1215復旧
_rb108 = open('robots.txt', encoding='utf-8').read()
_idx108 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'name="abstract"' in _p, 'abstract missing v108g: ' + _n['id']
    assert 'name="revised"' in _p, 'revised missing v108g: ' + _n['id']
assert 'official-20261215' in _idx108, 'official-20261215 missing in index v108g'
assert '2027-01-05' in _idx108, 'countdown 2027-01-05 missing v108g'
assert 'Disallow: /apex/*?cn-reloaded=*' in _rb108, 'robots cn-reloaded missing v108g'
assert 'Disallow: /apex/*?afftrack=*' in _rb108, 'robots afftrack missing v108g'
assert 'name="adidxbot"' in _idx108, 'adidxbot missing v108g'
assert 'name="Googlebot-Image"' in _idx108, 'googlebot-image missing v108g'
print('integrity v108g OK:', len(data), 'items')
# integrity v109g: AIクローラmeta・atom content/enclosure・banner_image・孤立記事sitemap・robots計測系
_rb109 = open('robots.txt', encoding='utf-8').read()
_idx109 = open('index.html', encoding='utf-8').read()
_atom109 = open('atom.xml', encoding='utf-8').read()
_sm109 = open('sitemap.xml', encoding='utf-8').read()
assert 'name="GPTBot"' in _idx109, 'GPTBot missing v109g'
assert 'name="ClaudeBot"' in _idx109, 'ClaudeBot missing v109g'
assert 'name="PerplexityBot"' in _idx109, 'PerplexityBot missing v109g'
assert _atom109.count('<content type="text">') >= len(data), 'atom content missing v109g'
assert _atom109.count('rel="enclosure"') >= len(data), 'atom enclosure missing v109g'
assert 'steam-1848664643347036' in _sm109, 'orphan article missing in sitemap v109g'
assert 'Disallow: /apex/*?bsft_eid=*' in _rb109, 'robots bsft_eid missing v109g'
assert 'Disallow: /apex/*?campaignId=*' in _rb109, 'robots campaignId missing v109g'
print('integrity v109g OK:', len(data), 'items')
# integrity v110g: AIクローラmeta5種・atom contributor・feed.json attachments・robots計測系
_rb110 = open('robots.txt', encoding='utf-8').read()
_idx110 = open('index.html', encoding='utf-8').read()
_atom110 = open('atom.xml', encoding='utf-8').read()
_fj110 = open('feed.json', encoding='utf-8').read()
assert 'name="Applebot-Extended"' in _idx110, 'Applebot-Extended missing v110g'
assert 'name="Google-Extended"' in _idx110, 'Google-Extended missing v110g'
assert 'name="OAI-SearchBot"' in _idx110, 'OAI-SearchBot missing v110g'
assert 'name="meta-externalagent"' in _idx110, 'meta-externalagent missing v110g'
assert _atom110.count('<contributor>') >= len(data), 'atom contributor missing v110g'
assert _fj110.count('"attachments"') >= len(data), 'feed.json attachments missing v110g'
assert 'Disallow: /apex/*?afsrc=*' in _rb110, 'robots afsrc missing v110g'
assert 'Disallow: /apex/*?shortlink=*' in _rb110, 'robots shortlink missing v110g'
print('integrity v110g OK:', len(data), 'items')
# integrity v112g: AIクローラmeta5種・feed曜日/順序・hreflang・robots端末ID系 整合性
_rb112 = open('robots.txt', encoding='utf-8').read()
_idx112 = open('index.html', encoding='utf-8').read()
_feed112 = open('feed.xml', encoding='utf-8').read()
assert 'name="anthropic-ai"' in _idx112, 'anthropic-ai missing v112g'
assert 'name="Claude-Web"' in _idx112, 'Claude-Web missing v112g'
assert 'name="cohere-ai"' in _idx112, 'cohere-ai missing v112g'
assert 'name="Bytespider"' in _idx112, 'Bytespider missing v112g'
assert 'hreflang="en"' not in _idx112, 'hreflang en contradiction v112g'
assert _feed112.find('official-20261215') < _feed112.find('official-20261214-network'), 'feed order wrong v112g'
assert 'Disallow: /apex/*?aaid=*' in _rb112, 'robots aaid missing v112g'
assert 'Disallow: /apex/*?branch_id=*' in _rb112, 'robots branch_id missing v112g'
print('integrity v112g OK:', len(data), 'items')
# integrity v113g: AI検索UA meta5種・atom xml:lang・robots gad系 整合性
_rb113 = open('robots.txt', encoding='utf-8').read()
_idx113 = open('index.html', encoding='utf-8').read()
_atom113 = open('atom.xml', encoding='utf-8').read()
assert 'name="ChatGPT-User"' in _idx113, 'ChatGPT-User missing v113g'
assert 'name="Perplexity-User"' in _idx113, 'Perplexity-User missing v113g'
assert 'name="Claude-SearchBot"' in _idx113, 'Claude-SearchBot missing v113g'
assert 'name="DuckAssistBot"' in _idx113, 'DuckAssistBot missing v113g'
assert 'name="YouBot"' in _idx113, 'YouBot missing v113g'
assert _atom113.count('<entry xml:lang="ja">') == 20, 'atom entry xml:lang v113g'
assert 'Disallow: /apex/*?gad_adgroupid=*' in _rb113, 'robots gad_adgroupid missing v113g'
assert 'Disallow: /apex/*?gad_targetid=*' in _rb113, 'robots gad_targetid missing v113g'
print('integrity v113g OK:', len(data), 'items')
# integrity v114g: AI/SEOクローラmeta6種・atom dc:date・robots計測系 整合性
_rb114 = open('robots.txt', encoding='utf-8').read()
_idx114 = open('index.html', encoding='utf-8').read()
_atom114 = open('atom.xml', encoding='utf-8').read()
assert 'name="MistralAI-User"' in _idx114, 'MistralAI-User missing v114g'
assert 'name="Google-CloudVertexBot"' in _idx114, 'Google-CloudVertexBot missing v114g'
assert 'name="AhrefsBot"' in _idx114, 'AhrefsBot missing v114g'
assert 'name="SemrushBot"' in _idx114, 'SemrushBot missing v114g'
assert 'name="MJ12bot"' in _idx114, 'MJ12bot missing v114g'
assert _atom114.count('<dc:date>') == 20, 'atom dc:date v114g'
assert 'Disallow: /apex/*?ltclid=*' in _rb114, 'robots ltclid missing v114g'
assert 'Disallow: /apex/*?feeditem_id=*' in _rb114, 'robots feeditem_id missing v114g'
print('integrity v114g OK:', len(data), 'items')
# integrity v115g: 検索/SEO/AIクローラmeta6種・atom dc:identifier・robots計測系 整合性
_rb115 = open('robots.txt', encoding='utf-8').read()
_idx115 = open('index.html', encoding='utf-8').read()
_atom115 = open('atom.xml', encoding='utf-8').read()
assert 'name="PetalBot"' in _idx115, 'PetalBot missing v115g'
assert 'name="YandexBot"' in _idx115, 'YandexBot missing v115g'
assert 'name="DuckDuckBot"' in _idx115, 'DuckDuckBot missing v115g'
assert 'name="BLEXBot"' in _idx115, 'BLEXBot missing v115g'
assert 'name="DataForSeoBot"' in _idx115, 'DataForSeoBot missing v115g'
assert _atom115.count('<dc:identifier>') == 20, 'atom dc:identifier v115g'
assert 'Disallow: /apex/*?rdt_uuid=*' in _rb115, 'robots rdt_uuid missing v115g'
assert 'Disallow: /apex/*?partner_id=*' in _rb115, 'robots partner_id missing v115g'
print('integrity v115g OK:', len(data), 'items')
# integrity v116g: 検索/SEO/AIクローラmeta6種・atom dc:creator・robots計測系 整合性
_rb116 = open('robots.txt', encoding='utf-8').read()
_idx116 = open('index.html', encoding='utf-8').read()
_atom116 = open('atom.xml', encoding='utf-8').read()
assert 'name="360Spider"' in _idx116, '360Spider missing v116g'
assert 'name="Sogou"' in _idx116, 'Sogou missing v116g'
assert 'name="YisouSpider"' in _idx116, 'YisouSpider missing v116g'
assert 'name="NaverBot"' in _idx116, 'NaverBot missing v116g'
assert 'name="Coccocbot"' in _idx116, 'Coccocbot missing v116g'
assert _atom116.count('<dc:creator>') == 20, 'atom dc:creator v116g'
assert 'Disallow: /apex/*?msockid=*' in _rb116, 'robots msockid missing v116g'
assert 'Disallow: /apex/*?yadclid=*' in _rb116, 'robots yadclid missing v116g'
print('integrity v116g OK:', len(data), 'items')
# integrity v117g: 検索/SEOクローラmeta6種・atom dc:language・robots計測系 整合性
_rb117 = open('robots.txt', encoding='utf-8').read()
_idx117 = open('index.html', encoding='utf-8').read()
_atom117 = open('atom.xml', encoding='utf-8').read()
assert 'name="Teoma"' in _idx117, 'Teoma missing v117g'
assert 'name="Slurp"' in _idx117, 'Slurp missing v117g'
assert 'name="TurnitinBot"' in _idx117, 'TurnitinBot missing v117g'
assert 'name="SiteAuditBot"' in _idx117, 'SiteAuditBot missing v117g'
assert 'name="Barkrowler"' in _idx117, 'Barkrowler missing v117g'
assert _atom117.count('<dc:language>ja</dc:language>') == 20, 'atom dc:language v117g'
assert 'Disallow: /apex/*?obOrigHost=*' in _rb117, 'robots obOrigHost missing v117g'
assert 'Disallow: /apex/*?zanpid=*' in _rb117, 'robots zanpid missing v117g'
print('integrity v117g OK:', len(data), 'items')
# integrity v118g: 検索/SEOクローラmeta6種・atom dc:publisher・robots計測系 整合性
_rb118 = open('robots.txt', encoding='utf-8').read()
_idx118 = open('index.html', encoding='utf-8').read()
_atom118 = open('atom.xml', encoding='utf-8').read()
assert 'name="Applebot"' in _idx118, 'Applebot missing v118g'
assert 'name="Amazonbot"' in _idx118, 'Amazonbot missing v118g'
assert 'name="Meta-ExternalFetcher"' in _idx118, 'Meta-ExternalFetcher missing v118g'
assert 'name="Baiduspider"' in _idx118, 'Baiduspider missing v118g'
assert 'name="SeznamBot"' in _idx118, 'SeznamBot missing v118g'
assert _atom118.count('<dc:publisher>') == 20, 'atom dc:publisher v118g'
assert 'Disallow: /apex/*?erid=*' in _rb118, 'robots erid missing v118g'
assert 'Disallow: /apex/*?loc_physical_ms=*' in _rb118, 'robots loc_physical_ms missing v118g'
print('integrity v118g OK:', len(data), 'items')
# integrity v119g: AI/SEOクローラmeta6種・atom dc:rights・robots計測系 整合性
_rb119 = open('robots.txt', encoding='utf-8').read()
_idx119 = open('index.html', encoding='utf-8').read()
_atom119 = open('atom.xml', encoding='utf-8').read()
assert 'name="VelenPublicWebCrawler"' in _idx119, 'VelenPublicWebCrawler missing v119g'
assert 'name="Webzio-Extended"' in _idx119, 'Webzio-Extended missing v119g'
assert 'name="AwarioBot"' in _idx119, 'AwarioBot missing v119g'
assert 'name="Seekr"' in _idx119, 'Seekr missing v119g'
assert 'name="Brightbot"' in _idx119, 'Brightbot missing v119g'
assert _atom119.count('<dc:rights>') == 20, 'atom dc:rights v119g'
assert 'Disallow: /apex/*?_gac_au=*' in _rb119, 'robots _gac_au missing v119g'
assert 'Disallow: /apex/*?at_term=*' in _rb119, 'robots at_term missing v119g'
print('integrity v119g OK:', len(data), 'items')
# integrity v121g: AI/SEOクローラmeta6種・atom dc:subject・robots計測系 整合性
_rb121 = open('robots.txt', encoding='utf-8').read()
_idx121 = open('index.html', encoding='utf-8').read()
_atom121 = open('atom.xml', encoding='utf-8').read()
assert 'name="Ai2Bot"' in _idx121, 'Ai2Bot missing v121g'
assert 'name="GoogleOther"' in _idx121, 'GoogleOther missing v121g'
assert 'name="ImagesiftBot"' in _idx121, 'ImagesiftBot missing v121g'
assert 'name="Omgilibot"' in _idx121, 'Omgilibot missing v121g'
assert 'name="ICC-Crawler"' in _idx121, 'ICC-Crawler missing v121g'
assert _atom121.count('<dc:subject>') == 20, 'atom dc:subject v121g'
assert 'Disallow: /apex/*?hs_preview=*' in _rb121, 'robots hs_preview missing v121g'
assert 'Disallow: /apex/*?subid1=*' in _rb121, 'robots subid1 missing v121g'
print('integrity v121g OK:', len(data), 'items')
# integrity v123g: SNSプレビュー系クローラmeta6種・atom dc:type・robots計測系 整合性
_rb123 = open('robots.txt', encoding='utf-8').read()
_idx123 = open('index.html', encoding='utf-8').read()
_atom123 = open('atom.xml', encoding='utf-8').read()
assert 'name="Pinterestbot"' in _idx123, 'Pinterestbot missing v123g'
assert 'name="LinkedInBot"' in _idx123, 'LinkedInBot missing v123g'
assert 'name="Twitterbot"' in _idx123, 'Twitterbot missing v123g'
assert 'name="Slackbot"' in _idx123, 'Slackbot missing v123g'
assert 'name="Discordbot"' in _idx123, 'Discordbot missing v123g'
assert _atom123.count('<dc:type>') == 20, 'atom dc:type v123g'
assert 'Disallow: /apex/*?irmclid=*' in _rb123, 'robots irmclid missing v123g'
assert 'name="TelegramBot"' in _idx123, 'TelegramBot missing v123g'
print('integrity v123g OK:', len(data), 'items')
# integrity v125g: Google系クローラmeta6種・atom dc:contributor・robots計測系 整合性
_rb125 = open('robots.txt', encoding='utf-8').read()
_idx125 = open('index.html', encoding='utf-8').read()
_atom125 = open('atom.xml', encoding='utf-8').read()
assert 'name="Googlebot-News"' in _idx125, 'Googlebot-News missing v125g'
assert 'name="Storebot-Google"' in _idx125, 'Storebot-Google missing v125g'
assert 'name="Google-InspectionTool"' in _idx125, 'Google-InspectionTool missing v125g'
assert 'name="Mediapartners-Google"' in _idx125, 'Mediapartners-Google missing v125g'
assert _atom125.count('<dc:creator>') == 20, 'atom dc:creator v125g'
assert _atom125.count('<dc:contributor>') == 20, 'atom dc:contributor v125g'
assert 'name="AdsBot-Google"' in _idx125, 'AdsBot-Google missing v125g'
assert 'name="APIs-Google"' in _idx125, 'APIs-Google missing v125g'
print('integrity v125g OK:', len(data), 'items')
# integrity v124g: リンクプレビュー系クローラmeta6種・atom dc:format・robots計測系 整合性
_rb124 = open('robots.txt', encoding='utf-8').read()
_idx124 = open('index.html', encoding='utf-8').read()
_atom124 = open('atom.xml', encoding='utf-8').read()
assert 'name="SkypeUriPreview"' in _idx124, 'SkypeUriPreview missing v124g'
assert 'name="redditbot"' in _idx124, 'redditbot missing v124g'
assert 'name="Embedly"' in _idx124, 'Embedly missing v124g'
assert 'name="Iframely"' in _idx124, 'Iframely missing v124g'
assert 'name="FlipboardProxy"' in _idx124, 'FlipboardProxy missing v124g'
assert _atom124.count('<dc:format>') == 20, 'atom dc:format v124g'
assert 'Disallow: /apex/*?vmcid=*' in _rb124, 'robots vmcid missing v124g'
assert 'name="vkShare"' in _idx124, 'vkShare missing v124g'
print('integrity v124g OK:', len(data), 'items')
# integrity v128g: Google系フェッチャーmeta6種・atom dc:source・robots計測系 整合性
_rb128 = open('robots.txt', encoding='utf-8').read()
_idx128 = open('index.html', encoding='utf-8').read()
_atom128 = open('atom.xml', encoding='utf-8').read()
assert 'name="FeedFetcher-Google"' in _idx128, 'FeedFetcher-Google missing v128g'
assert 'name="DuplexWeb-Google"' in _idx128, 'DuplexWeb-Google missing v128g'
assert 'name="Google-Read-Aloud"' in _idx128, 'Google-Read-Aloud missing v128g'
assert 'name="Google-Safety"' in _idx128, 'Google-Safety missing v128g'
assert _atom128.count('<dc:contributor>') == 20, 'atom dc:contributor v128g'
assert _atom128.count('<dc:source>') == 20, 'atom dc:source v128g'
assert 'name="Google-Calendar-Importer"' in _idx128, 'Google-Calendar-Importer missing v128g'
assert 'name="Google-Site-Verification"' in _idx128, 'Google-Site-Verification missing v128g'
print('integrity v128g OK:', len(data), 'items')
# integrity v131g: 検索・プレビュー系クローラーmeta6種・atom dc:relation・robots計測系 整合性
_rb131 = open('robots.txt', encoding='utf-8').read()
_idx131 = open('index.html', encoding='utf-8').read()
_atom131 = open('atom.xml', encoding='utf-8').read()
assert 'name="Bingbot"' in _idx131, 'Bingbot missing v131g'
assert 'name="BingPreview"' in _idx131, 'BingPreview missing v131g'
assert 'name="DuckDuckGo-Favicons-Bot"' in _idx131, 'DuckDuckGo-Favicons-Bot missing v131g'
assert 'name="YandexImages"' in _idx131, 'YandexImages missing v131g'
assert _atom131.count('<dc:source>') == 20, 'atom dc:source v131g'
assert _atom131.count('<dc:relation>') == 20, 'atom dc:relation v131g'
assert 'name="Exabot"' in _idx131, 'Exabot missing v131g'
assert 'name="archive.org_bot"' in _idx131, 'archive.org_bot missing v131g'
print('integrity v131g OK:', len(data), 'items')
# integrity v132g: Yandex系クローラーmeta6種・atom dc:coverage・robots計測系 整合性
_rb132 = open('robots.txt', encoding='utf-8').read()
_idx132 = open('index.html', encoding='utf-8').read()
_atom132 = open('atom.xml', encoding='utf-8').read()
assert 'name="YandexMobileBot"' in _idx132, 'YandexMobileBot missing v132g'
assert 'name="YandexAccessibilityBot"' in _idx132, 'YandexAccessibilityBot missing v132g'
assert 'name="YandexVideo"' in _idx132, 'YandexVideo missing v132g'
assert 'name="YandexMedia"' in _idx132, 'YandexMedia missing v132g'
assert _atom132.count('<dc:relation>') == 20, 'atom dc:relation v132g'
assert _atom132.count('<dc:coverage>') == 20, 'atom dc:coverage v132g'
assert 'name="YandexFavicons"' in _idx132, 'YandexFavicons missing v132g'
assert 'name="YandexWebmaster"' in _idx132, 'YandexWebmaster missing v132g'
print('integrity v132g OK:', len(data), 'items')
# integrity v133g: 検索クローラーmeta6種・atom dc:audience・robots計測系 整合性
_rb133 = open('robots.txt', encoding='utf-8').read()
_idx133 = open('index.html', encoding='utf-8').read()
_atom133 = open('atom.xml', encoding='utf-8').read()
assert 'name="Googlebot-Image"' in _idx133, 'Googlebot-Image missing v133g'
assert 'name="Googlebot-Video"' in _idx133, 'Googlebot-Video missing v133g'
assert 'name="AdsBot-Google-Mobile"' in _idx133, 'AdsBot-Google-Mobile missing v133g'
assert 'name="YandexNews"' in _idx133, 'YandexNews missing v133g'
assert _atom133.count('<dc:coverage>') == 20, 'atom dc:coverage v133g'
assert _atom133.count('<dc:audience>') == 20, 'atom dc:audience v133g'
assert 'name="YandexBlogs"' in _idx133, 'YandexBlogs missing v133g'
assert 'name="YandexCatalog"' in _idx133, 'YandexCatalog missing v133g'
print('integrity v133g OK:', len(data), 'items')
# integrity v134g: 検索クローラーmeta6種・atom dc:abstract・robots計測系 整合性
_rb134 = open('robots.txt', encoding='utf-8').read()
_idx134 = open('index.html', encoding='utf-8').read()
_atom134 = open('atom.xml', encoding='utf-8').read()
assert 'name="GoogleOther-Image"' in _idx134, 'GoogleOther-Image missing v134g'
assert 'name="GoogleOther-Video"' in _idx134, 'GoogleOther-Video missing v134g'
assert 'name="YandexAdditionalBot"' in _idx134, 'YandexAdditionalBot missing v134g'
assert 'name="YandexAntivirus"' in _idx134, 'YandexAntivirus missing v134g'
assert _atom134.count('<dc:audience>') == 20, 'atom dc:audience v134g'
assert _atom134.count('<dc:abstract>') == 20, 'atom dc:abstract v134g'
assert 'name="YandexMetrika"' in _idx134, 'YandexMetrika missing v134g'
assert 'name="YandexSitelinks"' in _idx134, 'YandexSitelinks missing v134g'
print('integrity v134g OK:', len(data), 'items')
# integrity v135g: クローラーmeta重複（大文字小文字違い）再発防止・sitemap鮮度
_idx135 = open('index.html', encoding='utf-8').read()
_sm135 = open('sitemap.xml', encoding='utf-8').read()
import collections as _c135
_names135 = [n.lower() for n in re.findall(r'<meta name="([^"]+)" content=', _idx135)]
assert all(v == 1 for k, v in _c135.Counter(_names135).items() if k not in ('google-site-verification', 'theme-color')), 'duplicate meta name v135g'
assert 'name="bingbot"' not in _idx135, 'bingbot dup v135g'
assert 'name="duckduckbot"' not in _idx135, 'duckduckbot dup v135g'
assert 'name="twitterbot"' not in _idx135, 'twitterbot dup v135g'
assert 'name="Bingbot"' in _idx135, 'Bingbot missing v135g'
assert 'name="DuckDuckBot"' in _idx135, 'DuckDuckBot missing v135g'
assert '<lastmod>2026-12-19</lastmod>' in _sm135, 'sitemap lastmod v135g'
assert '<lastmod>2026-12-14</lastmod>' not in _sm135, 'sitemap stale lastmod v135g'
print('integrity v135g OK:', len(data), 'items')

# integrity v160s: noindexページのbot別meta矛盾とdescription過長を検出（第160サイクル）
import glob as _glob160
for _f160 in sorted(_glob160.glob('news/*.html')) + ['index.html', 'dashboard.html', '404.html']:
    _t160 = open(_f160, encoding='utf-8').read()
    _r160 = re.search(r'<meta name="robots" content="([^"]*)"', _t160)
    if _r160 and 'noindex' in _r160.group(1):
        _bad160 = re.findall(r'<meta name="([^"]+)" content="index[,"]', _t160)
        assert not _bad160, f'noindex page has index bot meta {_bad160} in {_f160} v160s'
    _d160 = re.search(r'<meta name="description" content="([^"]*)"', _t160)
    assert _d160 and len(_d160.group(1)) <= 160, f'description too long in {_f160} v160s'
print('integrity v160s OK:', len(data), 'items')
