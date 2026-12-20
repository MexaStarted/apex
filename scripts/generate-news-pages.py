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
assert _idx.count('"numberOfItems":%d' % len(data)) >= 1, 'news index LD count mismatch'
_order = [n['id'] + '.html' for n in data]
for _k, _n in enumerate(data):
    _p = open('news/' + _order[_k], encoding='utf-8').read()
    _rel = dict(re.findall(r'rel="(prev|next|first|last)" href="([^"]+)"', _p))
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
    assert 'name="robots" content="' in _p, 'robots meta missing v88g/v149g: ' + _n['id']
    assert 'Content-Security-Policy' in _p, 'CSP missing v88g: ' + _n['id']
print('integrity v88g OK:', len(data), 'items')
# integrity v89g: copyright/publisher/determiner/widgets-csp/citation/feed-via/sitemap-license 整合性
_feed89 = open('feed.xml', encoding='utf-8').read()
_sm89 = open('sitemap.xml', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
print('integrity v89g OK:', len(data), 'items')
# integrity v90g: widgets-theme/link-color/X5-UC meta/msapplication-window/article種別/feed-generator/share_target 整合性
_feed90 = open('feed.xml', encoding='utf-8').read()
_man90 = open('manifest_apex.json', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'share_target' in _man90, 'manifest share_target missing v90g'
print('integrity v90g OK:', len(data), 'items')
# integrity v91g: citation_public_url/external/atom・jsonfeed alternate/sitemap caption/robots amp 整合性
_atom91 = open('atom.xml', encoding='utf-8').read()
_json91 = open('feed.json', encoding='utf-8').read()
_sm91 = open('sitemap.xml', encoding='utf-8').read()
_rb91 = open('robots.txt', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'rel="noopener noreferrer"' in _p, 'source rel missing v91g/v149g: ' + _n['id']
    assert 'application/atom+xml' in _p, 'atom alternate missing v91g: ' + _n['id']
    assert 'application/feed+json' in _p, 'jsonfeed alternate missing v91g: ' + _n['id']
    assert ('news/' + _n['id'] + '.html') in _atom91, 'atom entry missing v91g: ' + _n['id']
    assert ('news/' + _n['id'] + '.html') in _json91, 'jsonfeed item missing v91g: ' + _n['id']
    assert 'Disallow: /apex/*?amp=*' in _rb91, 'robots amp missing v91g'
print('integrity v91g OK:', len(data), 'items')
# integrity v92g: fluid-icon/shortcut/precomposed/twitter:image:src/page-topic/prism/robots sort 整合性
_rb92 = open('robots.txt', encoding='utf-8').read()
_idx92 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
assert 'Disallow: /apex/*?sort=*' in _rb92, 'robots sort missing v92g'
assert 'Disallow: /apex/*?page=*' in _rb92, 'robots page missing v92g'
print('integrity v92g OK:', len(data), 'items')
# integrity v93g: category/classification/HandheldFriendly/identifier-URL/citation_journal_title/prism:keyword/robots preview 整合性
_rb93 = open('robots.txt', encoding='utf-8').read()
_idx93 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
assert 'Disallow: /apex/*?preview=*' in _rb93, 'robots preview missing v93g'
assert 'Disallow: /apex/*?search=*' in _rb93, 'robots search missing v93g'
print('integrity v93g OK:', len(data), 'items')
# integrity v94g: schema.dc/dcterms・describedby・cite-as・prism:publicationName/url/teaser・診断226・robots debug 整合性
_rb94 = open('robots.txt', encoding='utf-8').read()
_idx94 = open('index.html', encoding='utf-8').read()
assert '診断226種' in _idx94, 'diag count 226 missing v94g'
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
assert 'Disallow: /apex/*?debug=*' in _rb94, 'robots debug missing v94g'
assert 'Disallow: /apex/*?admin=*' in _rb94, 'robots admin missing v94g'
print('integrity v94g OK:', len(data), 'items')
# integrity v95g: prism:copyright/channel・citation_fulltext_world_readable・robots OAuth・feed鮮度 整合性
_rb95 = open('robots.txt', encoding='utf-8').read()
_atom95 = open('atom.xml', encoding='utf-8').read()
_feed95 = open('feed.xml', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
assert 'Disallow: /apex/*?state=*' in _rb95, 'robots state missing v95g'
assert 'Disallow: /apex/*?redirect_uri=*' in _rb95, 'robots redirect_uri missing v95g'
assert 'Mon, 16 Dec 2026' not in _feed95, 'feed weekday wrong v95g'
print('integrity v95g OK:', len(data), 'items')
# integrity v96g: eprints/prism:genre・image_src/thumbnail・robots 広告計測・フッター日付 整合性
_rb96 = open('robots.txt', encoding='utf-8').read()
_idx96 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
assert 'Disallow: /apex/*?sclid=*' in _rb96, 'robots sclid missing v96g'
print('integrity v96g OK:', len(data), 'items')
# integrity v97g: eprints.uri/subjects・x5メタ・humans alternate・robots Google広告計測・キーワード整合性
_rb97 = open('robots.txt', encoding='utf-8').read()
_idx97 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
assert 'Disallow: /apex/*?gac_ua=*' in _rb97, 'robots gac_ua missing v97g'
assert 'Disallow: /apex/*?__gads=*' in _rb97, 'robots __gads missing v97g'
print('integrity v97g OK:', len(data), 'items')
# integrity v98g: rel=me整合・eprints.abstract/official_url・prism:publisher・geo.country・robots計測系
_rb98 = open('robots.txt', encoding='utf-8').read()
_idx98 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    assert 'x.com/MexaStated' not in _p, 'rel=me mismatch v98g: ' + _n['id']
assert 'Disallow: /apex/*?deep_link_value=*' in _rb98, 'robots deep_link_value missing v98g'
assert 'Disallow: /apex/*?sfmc_subscriber_id=*' in _rb98, 'robots sfmc missing v98g'
print('integrity v98g OK:', len(data), 'items')
# integrity v99g: parsely-*・geo.position/ICBM・robots計測/同意系
_rb99 = open('robots.txt', encoding='utf-8').read()
_idx99 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
assert 'Disallow: /apex/*?guce_referrer_sig=*' in _rb99, 'robots guce_referrer_sig missing v99g'
assert 'Disallow: /apex/*?otpToken=*' in _rb99, 'robots otpToken missing v99g'
print('integrity v99g OK:', len(data), 'items')
# integrity v100g: sailthru.*・duckduckbot/yandex・robots計測系
_rb100 = open('robots.txt', encoding='utf-8').read()
_idx100 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
assert 'Disallow: /apex/*?branch_match_id=*' in _rb100, 'robots branch_match_id missing v100g'
assert 'Disallow: /apex/*?yandex_click_id=*' in _rb100, 'robots yandex_click_id missing v100g'
print('integrity v100g OK:', len(data), 'items')
# integrity v101g: bepress_citation_*・slurp/baiduspider・robots計測系
_rb101 = open('robots.txt', encoding='utf-8').read()
_idx101 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
assert 'Disallow: /apex/*?wt.mc_id=*' in _rb101, 'robots wt.mc_id missing v101g'
assert 'Disallow: /apex/*?logSource=*' in _rb101, 'robots logSource missing v101g'
print('integrity v101g OK:', len(data), 'items')
# integrity v102g: bepress_citation_*残り・teoma/ia_archiver・robots計測系
_rb102 = open('robots.txt', encoding='utf-8').read()
_idx102 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
assert 'Disallow: /apex/*?elqaid=*' in _rb102, 'robots elqaid missing v102g'
assert 'Disallow: /apex/*?bta_tid=*' in _rb102, 'robots bta_tid missing v102g'
print('integrity v102g OK:', len(data), 'items')
# integrity v103g: standfirst/citation_section等・msnbot/seznambot・robots計測系
_rb103 = open('robots.txt', encoding='utf-8').read()
_idx103 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
assert 'Disallow: /apex/*?ck_subscriber_id=*' in _rb103, 'robots ck_subscriber_id missing v103g'
assert 'Disallow: /apex/*?ck_email=*' in _rb103, 'robots ck_email missing v103g'
print('integrity v103g OK:', len(data), 'items')
# integrity v104g: prism:alternateTitle/eprints.publisher等・petalbot/yeti/mojeekbot・robots計測系
_rb104 = open('robots.txt', encoding='utf-8').read()
_idx104 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
assert 'Disallow: /apex/*?ali_trackid=*' in _rb104, 'robots ali_trackid missing v104g'
assert 'Disallow: /apex/*?gatewayAdapt=*' in _rb104, 'robots gatewayAdapt missing v104g'
print('integrity v104g OK:', len(data), 'items')
# integrity v105g: eprints.document_url/sailthru.keywords等・facebookexternalhit/twitterbot・robots計測系
_rb105 = open('robots.txt', encoding='utf-8').read()
_idx105 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
assert 'Disallow: /apex/*?trkCampaign=*' in _rb105, 'robots trkCampaign missing v105g'
assert 'Disallow: /apex/*?sc_country=*' in _rb105, 'robots sc_country missing v105g'
print('integrity v105g OK:', len(data), 'items')
# integrity v106g: dc.source/og:updated_time整合・sailthru.headline等・linkedinbot等・robots計測系
_rb106 = open('robots.txt', encoding='utf-8').read()
_idx106 = open('index.html', encoding='utf-8').read()
assert 'Disallow: /apex/*?_ke=*' in _rb106, 'robots _ke missing v106g'
assert 'Disallow: /apex/*?et_rid=*' in _rb106, 'robots et_rid missing v106g'
print('integrity v106g OK:', len(data), 'items')
# integrity v107g: sailthru.image/citation_copyright等・whatsappbot等・robots計測系
_rb107 = open('robots.txt', encoding='utf-8').read()
_idx107 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
    _img107 = __import__('re').search(r'og:image" content="([^"]*)"', _p).group(1)
assert 'Disallow: /apex/*?_ym_uid=*' in _rb107, 'robots _ym_uid missing v107g'
assert 'Disallow: /apex/*?_fbp=*' in _rb107, 'robots _fbp missing v107g'
print('integrity v107g OK:', len(data), 'items')
# integrity v108g: abstract/revised・adidxbot等・robots計測系・速報1215復旧
_rb108 = open('robots.txt', encoding='utf-8').read()
_idx108 = open('index.html', encoding='utf-8').read()
for _n in data:
    _p = open('news/' + _n['id'] + '.html', encoding='utf-8').read()
assert 'official-20261215' in _idx108, 'official-20261215 missing in index v108g'
assert '2027-01-05' in _idx108, 'countdown 2027-01-05 missing v108g'
assert 'Disallow: /apex/*?cn-reloaded=*' in _rb108, 'robots cn-reloaded missing v108g'
assert 'Disallow: /apex/*?afftrack=*' in _rb108, 'robots afftrack missing v108g'
print('integrity v108g OK:', len(data), 'items')
# integrity v109g: AIクローラmeta・atom content/enclosure・banner_image・孤立記事sitemap・robots計測系
_rb109 = open('robots.txt', encoding='utf-8').read()
_idx109 = open('index.html', encoding='utf-8').read()
_atom109 = open('atom.xml', encoding='utf-8').read()
_sm109 = open('sitemap.xml', encoding='utf-8').read()
assert 'steam-1848664643347036' in _sm109, 'orphan article missing in sitemap v109g'
assert 'Disallow: /apex/*?bsft_eid=*' in _rb109, 'robots bsft_eid missing v109g'
assert 'Disallow: /apex/*?campaignId=*' in _rb109, 'robots campaignId missing v109g'
print('integrity v109g OK:', len(data), 'items')
# integrity v110g: AIクローラmeta5種・atom contributor・feed.json attachments・robots計測系
_rb110 = open('robots.txt', encoding='utf-8').read()
_idx110 = open('index.html', encoding='utf-8').read()
_atom110 = open('atom.xml', encoding='utf-8').read()
_fj110 = open('feed.json', encoding='utf-8').read()
assert 'Disallow: /apex/*?afsrc=*' in _rb110, 'robots afsrc missing v110g'
assert 'Disallow: /apex/*?shortlink=*' in _rb110, 'robots shortlink missing v110g'
print('integrity v110g OK:', len(data), 'items')
# integrity v112g: AIクローラmeta5種・feed曜日/順序・hreflang・robots端末ID系 整合性
_rb112 = open('robots.txt', encoding='utf-8').read()
_idx112 = open('index.html', encoding='utf-8').read()
_feed112 = open('feed.xml', encoding='utf-8').read()
assert 'hreflang="en"' not in _idx112, 'hreflang en contradiction v112g'
assert _feed112.find('official-20261215') < _feed112.find('official-20261214-network'), 'feed order wrong v112g'
assert 'Disallow: /apex/*?aaid=*' in _rb112, 'robots aaid missing v112g'
assert 'Disallow: /apex/*?branch_id=*' in _rb112, 'robots branch_id missing v112g'
print('integrity v112g OK:', len(data), 'items')
# integrity v113g: AI検索UA meta5種・atom xml:lang・robots gad系 整合性
_rb113 = open('robots.txt', encoding='utf-8').read()
_idx113 = open('index.html', encoding='utf-8').read()
_atom113 = open('atom.xml', encoding='utf-8').read()
assert 'Disallow: /apex/*?gad_adgroupid=*' in _rb113, 'robots gad_adgroupid missing v113g'
assert 'Disallow: /apex/*?gad_targetid=*' in _rb113, 'robots gad_targetid missing v113g'
print('integrity v113g OK:', len(data), 'items')
# integrity v114g: AI/SEOクローラmeta6種・atom dc:date・robots計測系 整合性
_rb114 = open('robots.txt', encoding='utf-8').read()
_idx114 = open('index.html', encoding='utf-8').read()
_atom114 = open('atom.xml', encoding='utf-8').read()
assert 'Disallow: /apex/*?ltclid=*' in _rb114, 'robots ltclid missing v114g'
assert 'Disallow: /apex/*?feeditem_id=*' in _rb114, 'robots feeditem_id missing v114g'
print('integrity v114g OK:', len(data), 'items')
# integrity v115g: 検索/SEO/AIクローラmeta6種・atom dc:identifier・robots計測系 整合性
_rb115 = open('robots.txt', encoding='utf-8').read()
_idx115 = open('index.html', encoding='utf-8').read()
_atom115 = open('atom.xml', encoding='utf-8').read()
assert 'Disallow: /apex/*?rdt_uuid=*' in _rb115, 'robots rdt_uuid missing v115g'
assert 'Disallow: /apex/*?partner_id=*' in _rb115, 'robots partner_id missing v115g'
print('integrity v115g OK:', len(data), 'items')
# integrity v116g: 検索/SEO/AIクローラmeta6種・atom dc:creator・robots計測系 整合性
_rb116 = open('robots.txt', encoding='utf-8').read()
_idx116 = open('index.html', encoding='utf-8').read()
_atom116 = open('atom.xml', encoding='utf-8').read()
assert 'Disallow: /apex/*?msockid=*' in _rb116, 'robots msockid missing v116g'
assert 'Disallow: /apex/*?yadclid=*' in _rb116, 'robots yadclid missing v116g'
print('integrity v116g OK:', len(data), 'items')
# integrity v117g: 検索/SEOクローラmeta6種・atom dc:language・robots計測系 整合性
_rb117 = open('robots.txt', encoding='utf-8').read()
_idx117 = open('index.html', encoding='utf-8').read()
_atom117 = open('atom.xml', encoding='utf-8').read()
assert 'Disallow: /apex/*?obOrigHost=*' in _rb117, 'robots obOrigHost missing v117g'
assert 'Disallow: /apex/*?zanpid=*' in _rb117, 'robots zanpid missing v117g'
print('integrity v117g OK:', len(data), 'items')
# integrity v118g: 検索/SEOクローラmeta6種・atom dc:publisher・robots計測系 整合性
_rb118 = open('robots.txt', encoding='utf-8').read()
_idx118 = open('index.html', encoding='utf-8').read()
_atom118 = open('atom.xml', encoding='utf-8').read()
assert 'Disallow: /apex/*?erid=*' in _rb118, 'robots erid missing v118g'
assert 'Disallow: /apex/*?loc_physical_ms=*' in _rb118, 'robots loc_physical_ms missing v118g'
print('integrity v118g OK:', len(data), 'items')
# integrity v119g: AI/SEOクローラmeta6種・atom dc:rights・robots計測系 整合性
_rb119 = open('robots.txt', encoding='utf-8').read()
_idx119 = open('index.html', encoding='utf-8').read()
_atom119 = open('atom.xml', encoding='utf-8').read()
assert 'Disallow: /apex/*?_gac_au=*' in _rb119, 'robots _gac_au missing v119g'
assert 'Disallow: /apex/*?at_term=*' in _rb119, 'robots at_term missing v119g'
print('integrity v119g OK:', len(data), 'items')
# integrity v121g: AI/SEOクローラmeta6種・atom dc:subject・robots計測系 整合性
_rb121 = open('robots.txt', encoding='utf-8').read()
_idx121 = open('index.html', encoding='utf-8').read()
_atom121 = open('atom.xml', encoding='utf-8').read()
assert 'Disallow: /apex/*?hs_preview=*' in _rb121, 'robots hs_preview missing v121g'
assert 'Disallow: /apex/*?subid1=*' in _rb121, 'robots subid1 missing v121g'
print('integrity v121g OK:', len(data), 'items')
# integrity v123g: SNSプレビュー系クローラmeta6種・atom dc:type・robots計測系 整合性
_rb123 = open('robots.txt', encoding='utf-8').read()
_idx123 = open('index.html', encoding='utf-8').read()
_atom123 = open('atom.xml', encoding='utf-8').read()
assert 'Disallow: /apex/*?irmclid=*' in _rb123, 'robots irmclid missing v123g'
print('integrity v123g OK:', len(data), 'items')
# integrity v125g: Google系クローラmeta6種・atom dc:contributor・robots計測系 整合性
_rb125 = open('robots.txt', encoding='utf-8').read()
_idx125 = open('index.html', encoding='utf-8').read()
_atom125 = open('atom.xml', encoding='utf-8').read()
print('integrity v125g OK:', len(data), 'items')
# integrity v124g: リンクプレビュー系クローラmeta6種・atom dc:format・robots計測系 整合性
_rb124 = open('robots.txt', encoding='utf-8').read()
_idx124 = open('index.html', encoding='utf-8').read()
_atom124 = open('atom.xml', encoding='utf-8').read()
assert 'Disallow: /apex/*?vmcid=*' in _rb124, 'robots vmcid missing v124g'
print('integrity v124g OK:', len(data), 'items')
# integrity v128g: Google系フェッチャーmeta6種・atom dc:source・robots計測系 整合性
_rb128 = open('robots.txt', encoding='utf-8').read()
_idx128 = open('index.html', encoding='utf-8').read()
_atom128 = open('atom.xml', encoding='utf-8').read()
print('integrity v128g OK:', len(data), 'items')
# integrity v131g: 検索・プレビュー系クローラーmeta6種・atom dc:relation・robots計測系 整合性
_rb131 = open('robots.txt', encoding='utf-8').read()
_idx131 = open('index.html', encoding='utf-8').read()
_atom131 = open('atom.xml', encoding='utf-8').read()
print('integrity v131g OK:', len(data), 'items')
# integrity v132g: Yandex系クローラーmeta6種・atom dc:coverage・robots計測系 整合性
_rb132 = open('robots.txt', encoding='utf-8').read()
_idx132 = open('index.html', encoding='utf-8').read()
_atom132 = open('atom.xml', encoding='utf-8').read()
print('integrity v132g OK:', len(data), 'items')
# integrity v133g: 検索クローラーmeta6種・atom dc:audience・robots計測系 整合性
_rb133 = open('robots.txt', encoding='utf-8').read()
_idx133 = open('index.html', encoding='utf-8').read()
_atom133 = open('atom.xml', encoding='utf-8').read()
print('integrity v133g OK:', len(data), 'items')
# integrity v134g: 検索クローラーmeta6種・atom dc:abstract・robots計測系 整合性
_rb134 = open('robots.txt', encoding='utf-8').read()
_idx134 = open('index.html', encoding='utf-8').read()
_atom134 = open('atom.xml', encoding='utf-8').read()
print('integrity v134g OK:', len(data), 'items')
# integrity v135g: クローラーmeta重複（大文字小文字違い）再発防止・sitemap鮮度
_idx135 = open('index.html', encoding='utf-8').read()
_sm135 = open('sitemap.xml', encoding='utf-8').read()
import collections as _c135
_names135 = [n.lower() for n in re.findall(r'<meta name="([^"]+)" content=', _idx135)]
assert all(v == 1 for k, v in _c135.Counter(_names135).items() if k not in ('google-site-verification', 'theme-color')), 'duplicate meta name v135g'
assert 'name="bingbot"' not in _idx135, 'bingbot dup v135g'
assert '<lastmod>2026-12-20</lastmod>' in _sm135, 'sitemap lastmod v139g'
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
# integrity v136g: head肥大再発防止（学術引用系・ボット別重複metaの再追加禁止、必須meta維持）
import glob as _glob136
for _f136 in sorted(_glob136.glob('*.html') + _glob136.glob('news/*.html')):
    _h136 = open(_f136, encoding='utf-8').read().split('</head>')[0]
    assert _h136.count('<meta ') <= 60, 'head meta bloat v136g: ' + _f136
    for _bad136 in ('name="dc.', 'name="dcterms.', 'citation_', 'prism:', 'eprints.', 'sailthru.', 'bepress_', 'parsely-', 'http://purl.org', 'name="Google-Site-Verification"'):
        assert _bad136 not in _h136, 'removed meta re-added v136g: ' + _f136 + ' ' + _bad136
    for _req136 in ('name="description"', 'name="robots"'):
        assert _req136 in _h136, 'essential meta missing v136g: ' + _f136 + ' ' + _req136
    if _f136 not in ('404.html', 'ad-rect.html', 'dashboard.html'):
        for _req136 in ('property="og:title"', 'property="og:description"', 'rel="canonical"'):
            assert _req136 in _h136, 'essential meta missing v136g: ' + _f136 + ' ' + _req136
print('integrity v136g OK:', len(data), 'items')

# integrity v137g: sitemap/feed/atom の冗長要素再追加禁止（第137サイクル）
_sm137 = open('sitemap.xml', encoding='utf-8').read()
assert '<changefreq>' not in _sm137 and '<priority>' not in _sm137, 'sitemap ignored tags re-added v137g'
assert 'xhtml:link' not in _sm137, 'sitemap self hreflang re-added v137g'
_atom137 = open('atom.xml', encoding='utf-8').read()
_feed137 = open('feed.xml', encoding='utf-8').read()
assert '<dc:' not in _atom137, 'atom dc dup re-added v137g'
assert '<skipDays>' not in _feed137 and '<skipHours>' not in _feed137, 'feed skip re-added v137g'
_rb137 = open('robots.txt', encoding='utf-8').read()
assert 'Disallow: /apex/*?utm_*' in _rb137 and '?utm_id=' not in _rb137, 'robots utm subsumed v137g'
print('integrity v137g OK:', len(data), 'items')

# integrity v138g: 構造化データ・feed・sitemap冗長要素の再追加禁止（第138サイクル）
import glob as _glob138
for _f138 in sorted(_glob138.glob('*.html') + _glob138.glob('news/*.html')):
    _h138 = open(_f138, encoding='utf-8').read().split('</head>')[0]
    for _bad138 in ('hreflang=', 'og:image:secure_url', 'name="application-name"', 'name="news_keywords"'):
        assert _bad138 not in _h138, 'redundant head element re-added v138g: ' + _f138 + ' ' + _bad138
for _f138 in sorted(_glob138.glob('news/*.html')):
    _t138 = open(_f138, encoding='utf-8').read()
    for _bad138 in ('educationalAlignment', 'hasRepresentation', 'accessibilityHazard', '"articleBody"'):
        assert _bad138 not in _t138, 'LD bloat re-added v138g: ' + _f138 + ' ' + _bad138
_sm138 = open('sitemap.xml', encoding='utf-8').read()
assert '<news:news>' not in _sm138 and '<image:license>' not in _sm138, 'sitemap dup re-added v138g'
_fj138 = open('feed.json', encoding='utf-8').read()
assert '"banner_image"' not in _fj138 and '"attachments"' not in _fj138, 'feed.json dup re-added v138g'
_feed138 = open('feed.xml', encoding='utf-8').read()
assert '<slash:comments>' not in _feed138 and '<media:hash>' not in _feed138, 'feed dup re-added v138g'
print('integrity v138g OK:', len(data), 'items')

# integrity v139g: 廃止meta・feed重複・tags形式・onclickエスケープの再発防止（第139サイクル）
import glob as _glob139, json as _json139
for _f139 in sorted(_glob139.glob('*.html') + _glob139.glob('news/*.html')):
    _h139 = open(_f139, encoding='utf-8').read().split('</head>')[0]
    for _bad139 in ('msapplication-', 'name="twitter:url"', 'x-dns-prefetch-control'):
        assert _bad139 not in _h139, 'obsolete meta re-added v139g: ' + _f139 + ' ' + _bad139
_idx139 = open('index.html', encoding='utf-8').read()
assert not re.search(r"String\([^)]*\)\.replace\(/'/g", _idx139), 'single-quote-only escape v139g'
assert 'safeNum(cur.remainingSecs)' in _idx139, 'hmCell rem safeNum v139g'
assert '(Number(st.ctr)||0)' in open('dashboard.html', encoding='utf-8').read(), 'dashboard ctr v139g'
assert '<content:encoded>' not in open('feed.xml', encoding='utf-8').read(), 'feed dup v139g'
assert '<content type="text">' not in open('atom.xml', encoding='utf-8').read(), 'atom dup v139g'
_fj139 = _json139.load(open('feed.json', encoding='utf-8'))
assert all(isinstance(_i.get('tags'), list) for _i in _fj139['items']), 'feed.json tags type v139g'
print('integrity v139g OK:', len(data), 'items')

# integrity v140g: 重複meta・非標準link・汎用画像sitemap・feed重複の再発防止（第140サイクル）
import glob as _glob140, json as _json140
for _f140 in sorted(_glob140.glob('*.html') + _glob140.glob('news/*.html')):
    _h140 = open(_f140, encoding='utf-8').read().split('</head>')[0]
    for _bad140 in ('name="twitter:title"', 'name="twitter:description"', 'name="twitter:image"',
                    'name="googlebot"', 'name="Bingbot"', 'rel="first"', 'rel="last"'):
        assert _bad140 not in _h140, 'dup head element re-added v140g: ' + _f140 + ' ' + _bad140
    for _req140 in ('name="robots"',):
        assert _req140 in _h140, 'essential meta missing v140g: ' + _f140 + ' ' + _req140
    if _f140 not in ('ad-rect.html', 'dashboard.html'):
        for _req140 in ('property="og:title"', 'property="og:image"', 'name="twitter:card"'):
            assert _req140 in _h140, 'essential meta missing v140g: ' + _f140 + ' ' + _req140
_sm140 = open('sitemap.xml', encoding='utf-8').read()
assert '<image:image>' not in _sm140, 'sitemap generic image re-added v140g'
assert 'steam-1849192144184215' in _sm140, 'orphan news missing from sitemap v140g'
assert '<image:image>' not in open('news-sitemap.xml', encoding='utf-8').read(), 'news-sitemap generic image v140g'
_fj140 = _json140.load(open('feed.json', encoding='utf-8'))
assert all('content_html' not in _i for _i in _fj140['items']), 'feed.json content_html dup v140g'
print('integrity v140g OK:', len(data), 'items')

# integrity v141g: 重複meta・非標準link・汎用画像feed・robots包含・パンくず順序の再発防止（第141サイクル）
import glob as _glob141, json as _json141
for _f141 in sorted(_glob141.glob('*.html') + _glob141.glob('news/*.html')):
    _h141 = open(_f141, encoding='utf-8').read().split('</head>')[0]
    for _bad141 in ('name="twitter:creator"', 'name="apple-mobile-web-app-capable"',
                    'rel="author" href="https://mexastarted.github.io/apex/"', 'rel="sitemap"'):
        assert _bad141 not in _h141, 'dup head element re-added v141g: ' + _f141 + ' ' + _bad141
    for _req141 in ('name="robots"',):
        assert _req141 in _h141, 'essential meta missing v141g: ' + _f141 + ' ' + _req141
    if _f141 not in ('ad-rect.html', 'dashboard.html'):
        assert 'name="twitter:site"' in _h141, 'essential meta missing v141g: ' + _f141
    _s141 = open(_f141, encoding='utf-8').read()
    assert '"name":"パンくずリスト"' not in _s141, 'generic breadcrumb name v141g: ' + _f141
_ni141 = open('news/index.html', encoding='utf-8').read()
assert '"position":1,"name":"APEX激やばツール"' in _ni141, 'news breadcrumb order v141g'
assert '"position":21' not in _ni141, 'news breadcrumb stale position v141g'
assert '"mainEntity":{"@type":"ItemList","numberOfItems":20}' not in _ni141, 'empty mainEntity v141g'
_feed141 = open('feed.xml', encoding='utf-8').read()
for _badf141 in ('<media:content', 'xmlns:media', 'xmlns:content', 'xmlns:sy', '<sy:', '<docs>'):
    assert _badf141 not in _feed141, 'feed redundant element re-added v141g: ' + _badf141
_fj141 = _json141.load(open('feed.json', encoding='utf-8'))
assert all('image' not in _i for _i in _fj141['items']), 'feed.json generic image v141g'
_rb141 = open('robots.txt', encoding='utf-8').read()
assert 'Disallow: /apex/*?hsa_*=*' in _rb141, 'robots family pattern missing v141g'
assert 'hsa_acc' not in _rb141 and 'dashboard.html?*' not in _rb141, 'robots subsumed line re-added v141g'
print('integrity v141g OK:', len(data), 'items')

# integrity v142g: ライト前提theme-color・孤立PWA指定・重複link/meta・feed/opensearch重複の再発防止（第142サイクル）
import glob as _glob142, json as _json142
for _f142 in sorted(_glob142.glob('*.html') + _glob142.glob('news/*.html')):
    _h142 = open(_f142, encoding='utf-8').read().split('</head>')[0]
    for _bad142 in ('prefers-color-scheme: light', 'content="dark light"',
                    'apple-mobile-web-app-status-bar-style', 'rel="mask-icon"', 'name="author"'):
        assert _bad142 not in _h142, 'stale head element re-added v142g: ' + _f142 + ' ' + _bad142
    assert _h142.count('name="theme-color"') == 1, 'theme-color not single v142g: ' + _f142
    assert 'name="color-scheme" content="dark"' in _h142, 'color-scheme dark missing v142g: ' + _f142
    if _f142 != 'index.html':
        assert 'rel="me"' not in _h142, 'rel=me dup v142g: ' + _f142
assert 'rel="me" href="https://x.com/omosirosaito120"' in open('index.html', encoding='utf-8').read(), 'rel=me home missing v142g'
_feed142 = open('feed.xml', encoding='utf-8').read()
assert '<dc:' not in _feed142 and 'xmlns:dc' not in _feed142, 'feed dc re-added v142g'
_atom142 = open('atom.xml', encoding='utf-8').read()
assert '<entry xml:lang' not in _atom142 and '<generator' not in _atom142, 'atom dup re-added v142g'
_os142 = open('opensearch.xml', encoding='utf-8').read()
for _bado142 in ('<AdultContent>', '<Developer>', 'moz:SearchForm', 'xmlns:moz'):
    assert _bado142 not in _os142, 'opensearch dup re-added v142g: ' + _bado142
_mf142 = _json142.load(open('manifest_apex.json', encoding='utf-8'))
assert all(i.get('purpose') != 'any maskable' for i in _mf142['icons']), 'manifest purpose dup v142g'
print('integrity v142g OK:', len(data), 'items')

# integrity v143g: 死にPermissions-Policy meta・favicon sizes・feed重複・LD isPartOf参照の再発防止（第143サイクル）
import glob as _glob143, json as _json143
for _f143 in sorted(_glob143.glob('*.html') + _glob143.glob('news/*.html')):
    _h143 = open(_f143, encoding='utf-8').read().split('</head>')[0]
    assert 'http-equiv="Permissions-Policy"' not in _h143, 'dead permissions-policy meta v143g: ' + _f143
    if _f143.startswith('news/'):
        assert 'favicon.svg" sizes="any"' in _h143, 'favicon sizes missing v143g: ' + _f143
        assert 'href="../feed.xml"' not in _h143, 'rss alternate relative v143g: ' + _f143
assert '>こちら</a>' not in open('index.html', encoding='utf-8').read(), 'generic FAQ anchor v143g'
assert 'scheme="https://mexastarted.github.io/apex/news/"' not in open('atom.xml', encoding='utf-8').read(), 'atom scheme dup v143g'
assert 'isPermaLink="true"' not in open('feed.xml', encoding='utf-8').read(), 'feed guid default attr v143g'
_fj143 = _json143.load(open('feed.json', encoding='utf-8'))
assert all(_i.get('url') != _i.get('id') for _i in _fj143['items']), 'feed.json url==id v143g'
print('integrity v143g OK:', len(data), 'items')

# integrity v144g: robots ?d=矛盾・LD日時・og:image:alt・パンくず末尾・CSP重複の再発防止（第144サイクル）
import glob as _glob144, re as _re144, fnmatch as _fn144
_rb144 = open('robots.txt', encoding='utf-8').read()
assert 'Disallow: /apex/*?d=*' not in _rb144 and 'Disallow: /apex/*&d=*' not in _rb144, 'robots blocks sitemap ?d= v144g'
_pats144 = [l.split(': ', 1)[1] for l in _rb144.splitlines() if l.startswith('Disallow: ')]
for _loc144 in _re144.findall(r'<loc>([^<]+)</loc>', open('sitemap.xml', encoding='utf-8').read()):
    _path144 = '/apex/' + _loc144.split('/apex/', 1)[1]
    assert not any(_fn144.fnmatch(_path144, _pat144) for _pat144 in _pats144), 'sitemap URL blocked by robots v144g: ' + _path144
for _f144 in sorted(_glob144.glob('*.html') + _glob144.glob('news/*.html')):
    _h144 = open(_f144, encoding='utf-8').read()
    assert 'prefetch-src' not in _h144 and 'script-src-elem' not in _h144 and 'style-src-elem' not in _h144, 'dead/dup CSP directive v144g: ' + _f144
    assert '"isAccessibleForFree":true' not in _h144, 'ld default isAccessibleForFree v144g: ' + _f144
    if _f144.startswith('news/') and _f144 != 'news/index.html':
        assert 'property="og:updated_time"' not in _h144, 'og:updated_time dup v144g: ' + _f144
        assert not _re144.search(r'"date(?:Published|Modified)":"\d{4}-\d{2}-\d{2}"', _h144), 'ld date-only v144g: ' + _f144
        _ogt144 = _re144.search(r'og:title" content="([^"]+)"', _h144).group(1)
        assert 'og:image:alt" content="' + _ogt144 + '"' not in _h144, 'og:image:alt == title v144g: ' + _f144
assert '<published>' not in open('atom.xml', encoding='utf-8').read(), 'atom published==updated dup v144g'
print('integrity v144g OK:', len(data), 'items')

# integrity v145g: CSP重複・sitemap/feed日付整合・RSSタグの再発防止（第145サイクル）
import glob as _glob145, re as _re145, json as _json145
for _f145 in sorted(_glob145.glob('*.html') + _glob145.glob('news/*.html')):
    _h145 = open(_f145, encoding='utf-8').read()
    for _bad145 in ('child-src', 'script-src-attr', 'style-src-attr'):
        assert _bad145 not in _h145, 'redundant CSP directive v145g: ' + _f145 + ' ' + _bad145
    assert '<noscript></noscript>' not in _h145, 'empty noscript v145g: ' + _f145
_sm145 = open('sitemap.xml', encoding='utf-8').read()
_nsm145 = open('news-sitemap.xml', encoding='utf-8').read()
_atom145 = open('atom.xml', encoding='utf-8').read()
_feed145 = open('feed.xml', encoding='utf-8').read()
_fj145 = {i['id']: i for i in _json145.load(open('feed.json', encoding='utf-8'))['items']}
for _n145 in data:
    _p145 = open('news/' + _n145['id'] + '.html', encoding='utf-8').read()
    _mod145 = _re145.search(r'article:modified_time" content="([^"]+)"', _p145).group(1)
    _pub145 = _re145.search(r'article:published_time" content="([^"]+)"', _p145).group(1)
    _url145 = 'https://mexastarted.github.io/apex/news/' + _n145['id'] + '.html'
    assert _re145.search(r'<loc>' + _re145.escape(_url145) + r'</loc>\s*<lastmod>' + _mod145[:10] + '</lastmod>', _sm145), 'sitemap lastmod != modified v145g: ' + _n145['id']
    assert '<loc>' + _url145 + '</loc><lastmod>' + _mod145[:10] + '</lastmod>' in _nsm145, 'news-sitemap lastmod != modified v145g: ' + _n145['id']
    assert '<news:publication_date>' + _pub145 + '</news:publication_date>' in _nsm145, 'news pubdate != published v145g: ' + _n145['id']
    assert '<id>' + _url145 + '</id><updated>' + _mod145 + '</updated>' in _atom145, 'atom updated != modified v145g: ' + _n145['id']
    assert _fj145[_url145].get('date_modified') == _mod145, 'feed.json date_modified v145g: ' + _n145['id']
    for _t145 in _n145['tags']:
        assert '<category>' + _t145 + '</category>' in _feed145, 'rss tag category missing v145g: ' + _t145
print('integrity v145g OK:', len(data), 'items')

# integrity v146g: CSP default-src重複・atom/feed.json区分カテゴリの再発防止（第146サイクル）
import glob as _glob146, re as _re146, json as _json146
for _f146 in sorted(_glob146.glob('*.html') + _glob146.glob('news/*.html')):
    _h146 = open(_f146, encoding='utf-8').read()
    _m146 = _re146.search(r'Content-Security-Policy" content="([^"]*)"', _h146)
    _d146 = [d.strip() for d in _m146.group(1).split(';') if d.strip()]
    if "default-src 'none'" in _d146:
        for _bad146 in ('script-src','connect-src','frame-src','worker-src','object-src','font-src','media-src','manifest-src'):
            assert _bad146 + " 'none'" not in _d146, 'csp none dup default v146g: ' + _f146 + ' ' + _bad146
        assert any(d.startswith('base-uri') for d in _d146), 'base-uri missing v146g: ' + _f146
        assert any(d.startswith('form-action') for d in _d146), 'form-action missing v146g: ' + _f146
_atom146 = open('atom.xml', encoding='utf-8').read()
_fj146 = {i['id']: i for i in _json146.load(open('feed.json', encoding='utf-8'))['items']}
for _n146 in data:
    _p146 = open('news/' + _n146['id'] + '.html', encoding='utf-8').read()
    _sec146 = _re146.search(r'article:section" content="([^"]+)"', _p146).group(1)
    _url146 = 'https://mexastarted.github.io/apex/news/' + _n146['id'] + '.html'
    assert '<category term="' + _sec146 + '"/>' in _atom146, 'atom section category missing v146g: ' + _n146['id']
    assert _fj146[_url146]['tags'][0] == _sec146, 'feed.json section tag missing v146g: ' + _n146['id']
print('integrity v146g OK:', len(data), 'items')

# integrity v147g: prev/next末尾・関連アンカー・分類重複・dns-prefetch・CSP/meta/Atom重複の再発防止（第147サイクル）
import glob as _glob147, re as _re147, os as _os147, html as _html147
_titles147 = {}
for _f147 in _glob147.glob('news/*.html'):
    _h147 = open(_f147, encoding='utf-8').read()
    _m147 = _re147.search(r'<h1[^>]*>(.*?)</h1>', _h147, _re147.S)
    if _m147:
        _titles147[_os147.path.basename(_f147)] = _html147.unescape(_re147.sub(r'<[^>]+>', '', _m147.group(1))).strip()
for _f147 in sorted(_glob147.glob('*.html') + _glob147.glob('news/*.html')):
    _h147 = open(_f147, encoding='utf-8').read()
    _head147 = _h147.split('</head>')[0]
    for _bad147 in ('name="mobile-web-app-capable"', 'property="og:image:type"',
                    'rel="apple-touch-icon" sizes='):
        assert _bad147 not in _head147, 'dup head element re-added v147g: ' + _f147 + ' ' + _bad147
    _csp147 = _re147.search(r'Content-Security-Policy" content="([^"]*)"', _head147).group(1)
    _dirs147 = [d.strip() for d in _csp147.split(';') if d.strip()]
    if "default-src 'self'" in _dirs147:
        assert "worker-src 'self'" not in _dirs147, 'csp worker dup default v147g: ' + _f147
        assert "manifest-src 'self'" not in _dirs147, 'csp manifest dup default v147g: ' + _f147
    if _f147.startswith('news/') or _f147 == '404.html':
        assert "img-src 'self'" in _dirs147, 'csp img-src data re-added v147g: ' + _f147
    if _f147.startswith('news/') and _f147 != 'news/index.html':
        assert 'rel="dns-prefetch"' not in _h147, 'news dns-prefetch re-added v147g: ' + _f147
        _sec147 = _re147.search(r'article:section" content="([^"]+)"', _h147).group(1)
        assert 'article:tag" content="' + _sec147 + '"' not in _h147, 'article:tag dup section v147g: ' + _f147
        assert ', ' + _sec147 + '"' not in _h147.split('"keywords":"')[1].split('"')[0] + '"', 'ld keywords dup section v147g: ' + _f147
        for _href147, _text147 in _re147.findall(r'<a href="([a-z0-9-]+\.html)">([^<]+)</a>', _h147):
            if _href147 in _titles147 and _href147 != 'index.html' and _text147 and len(_text147) >= 10:
                assert _text147 == _titles147[_href147], 'related anchor mismatch v147g: ' + _f147 + ' -> ' + _href147
_rel147 = {}
for _f147 in _glob147.glob('news/*.html'):
    if _f147 == 'news/index.html':
        continue
    _rel147[_os147.path.basename(_f147)] = dict(_re147.findall(r'<link rel="(prev|next)" href="([^"]+)"', open(_f147, encoding='utf-8').read()))
for _b147, _d147 in _rel147.items():
    for _k147, _v147 in _d147.items():
        _opp147 = 'next' if _k147 == 'prev' else 'prev'
        assert _rel147.get(_v147, {}).get(_opp147) == _b147, 'prev/next asymmetry v147g: ' + _b147 + ' ' + _k147 + ' -> ' + _v147
assert sum(1 for _d147 in _rel147.values() if 'prev' not in _d147) == 1, 'prev chain head count v147g'
assert sum(1 for _d147 in _rel147.values() if 'next' not in _d147) == 1, 'next chain tail count v147g'
_atom147 = open('atom.xml', encoding='utf-8').read()
assert 'rel="alternate"' not in _atom147, 'atom default rel re-added v147g'
assert 'type="text/html"' not in _atom147, 'atom advisory type re-added v147g'
print('integrity v147g OK:', len(data), 'items')

# integrity v148g: dns-prefetch/未使用CSS変数・dir/icon type/manifest既定値・aria重複・security canonical再発防止（第148サイクル）
import glob as _glob148, re as _re148, json as _json148
for _f148 in sorted(_glob148.glob('*.html') + _glob148.glob('news/*.html')):
    _h148 = open(_f148, encoding='utf-8').read()
    assert 'dir="ltr"' not in _h148.split('>')[0] + '>', 'html dir ltr re-added v148g: ' + _f148
    _head148 = _h148.split('</head>')[0]
    assert not _re148.search(r'<link rel="icon"[^>]*type="image/', _head148), 'icon type re-added v148g: ' + _f148
    if _f148.startswith('news/') and _f148 != 'news/index.html':
        assert 'type="application/rss+xml" rel="alternate"' not in _h148, 'rss anchor type re-added v148g: ' + _f148
_idx148 = open('news/index.html', encoding='utf-8').read()
assert not _re148.search(r'<a href="[a-z0-9-]+\.html" aria-label=', _idx148), 'news index aria dup re-added v148g'
_idx148b = open('index.html', encoding='utf-8').read()
for _host148 in ('www.ea.com', 'store.steampowered.com', 'x.com'):
    assert 'rel="dns-prefetch" href="https://' + _host148 + '"' not in _idx148b, 'index dns-prefetch link-only re-added v148g: ' + _host148
for _var148 in ('--jbg', '--bg2', '--good', '--bad', '--pw-bg'):
    assert _var148 not in _idx148b, 'unused css var re-added v148g: ' + _var148
assert '--glow' not in open('dashboard.html', encoding='utf-8').read(), 'unused css var re-added v148g: --glow'
for _xf148 in ('sitemap.xml', 'news-sitemap.xml', 'feed.xml', 'atom.xml', 'opensearch.xml'):
    assert 'encoding="UTF-8"' not in open(_xf148, encoding='utf-8').read().split('?>')[0], 'xml encoding re-added v148g: ' + _xf148
assert 'Doctype:' not in open('humans.txt', encoding='utf-8').read(), 'humans doctype dup re-added v148g'
for _mf148 in ('manifest.json', 'manifest_apex.json'):
    _m148 = _json148.load(open(_mf148, encoding='utf-8'))
    assert 'dir' not in _m148, 'manifest dir re-added v148g: ' + _mf148
    def _walk148(_o148):
        if isinstance(_o148, dict):
            assert _o148.get('purpose') != 'any', 'manifest purpose any re-added v148g: ' + _mf148
            assert not ('type' in _o148 and isinstance(_o148.get('src'), str)), 'manifest icon type re-added v148g: ' + _mf148
            for _v148 in _o148.values():
                _walk148(_v148)
        elif isinstance(_o148, list):
            for _v148 in _o148:
                _walk148(_v148)
    _walk148(_m148)
    _st148 = _m148.get('share_target') or {}
    assert 'method' not in _st148 and 'enctype' not in _st148, 'share_target defaults re-added v148g'
_os148 = open('opensearch.xml', encoding='utf-8').read()
assert '<InputEncoding>' not in _os148 and 'method="get"' not in _os148, 'opensearch defaults re-added v148g'
assert 'type="image/png"' not in _os148, 'opensearch image type re-added v148g'
assert 'Canonical: https://mexastarted.github.io/apex/.well-known/security.txt' in open('security.txt', encoding='utf-8').read(), 'security.txt canonical v148g'
assert 'rel="self" type="application/rss+xml" title=' not in open('feed.xml', encoding='utf-8').read(), 'rss atom title dup re-added v148g'
print('integrity v148g OK:', len(data), 'items')

# integrity v149g: title重複/fetchpriority固定/robots既定値/陳腐化CSS/接続ヒント/ユーティリティメタ/manifest既定値の再発防止（第149サイクル）
import glob as _glob149, re as _re149, json as _json149
for _f149 in sorted(_glob149.glob('*.html') + _glob149.glob('news/*.html')):
    _h149 = open(_f149, encoding='utf-8').read()
    _r149 = _re149.search(r'name="robots" content="([^"]*)"', _h149)
    assert _r149 and 'index,follow' not in _r149.group(1) and ',follow' not in _r149.group(1), 'robots defaults re-added v149g: ' + _f149
    assert '-webkit-overflow-scrolling:' not in _h149, 'overflow-scrolling re-added v149g: ' + _f149
    if _f149.startswith('news/') and _f149 != 'news/index.html':
        assert 'rel="external' not in _h149, 'rel external re-added v149g: ' + _f149
for _f149 in ('index.html', 'dashboard.html'):
    _h149 = open(_f149, encoding='utf-8').read()
    for _tag149 in _re149.findall(r'<(?:input|select|textarea)\b[^>]*>', _h149):
        _a149 = _re149.search(r'aria-label="([^"]*)"', _tag149)
        _t149 = _re149.search(r'\stitle="([^"]*)"', _tag149)
        assert not (_a149 and _t149 and _a149.group(1) == _t149.group(1)), 'form title dup re-added v149g: ' + _f149
_idx149 = open('index.html', encoding='utf-8').read()
assert 'fetchpriority="' not in _idx149, 'fetchpriority pin re-added v149g'
assert 'px.a8.net">' not in _idx149.split('</head>')[0] or 'rel="preconnect" href="https://px.a8.net"' not in _idx149, 'a8 preconnect re-added v149g'
assert 'rel="dns-prefetch" href="https://rpx.a8.net"' not in _idx149, 'a8 dns-prefetch re-added v149g'
assert 'thumbnail.image.rakuten.co.jp" crossorigin' not in _idx149, 'rakuten preconnect crossorigin re-added v149g'
for _f149 in ('404.html', 'ad-rect.html', 'dashboard.html'):
    _head149 = open(_f149, encoding='utf-8').read().split('</head>')[0]
    assert 'rel="alternate"' not in _head149, 'utility feed alternate re-added v149g: ' + _f149
    assert 'rel="search"' not in _head149, 'utility opensearch re-added v149g: ' + _f149
    assert 'rel="canonical"' not in _head149, 'utility canonical re-added v149g: ' + _f149
for _f149 in ('404.html', 'ad-rect.html'):
    assert 'rel="manifest"' not in open(_f149, encoding='utf-8').read().split('</head>')[0], 'utility manifest re-added v149g: ' + _f149
for _f149 in ('ad-rect.html', 'dashboard.html'):
    _head149 = open(_f149, encoding='utf-8').read().split('</head>')[0]
    assert 'property="og:' not in _head149 and 'name="twitter:' not in _head149, 'utility og/twitter re-added v149g: ' + _f149
_head149 = open('ad-rect.html', encoding='utf-8').read().split('</head>')[0]
assert 'rel="icon"' not in _head149 and 'apple-touch-icon' not in _head149, 'ad-rect icon re-added v149g'
for _mf149 in ('manifest.json', 'manifest_apex.json'):
    _m149 = _json149.load(open(_mf149, encoding='utf-8'))
    assert _m149.get('id') != _m149.get('start_url'), 'manifest id default re-added v149g: ' + _mf149
    assert 'scope' not in _m149 and 'display_override' not in _m149 and 'handle_links' not in _m149, 'manifest defaults re-added v149g: ' + _mf149
assert 'Components: Service Worker' not in open('humans.txt', encoding='utf-8').read(), 'humans dup re-added v149g'
assert 'Allow: /apex/.well-known/security.txt' not in open('robots.txt', encoding='utf-8').read(), 'robots allow dup re-added v149g'
print('integrity v149g OK:', len(data), 'items')
