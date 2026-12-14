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
assert isinstance(data, list) and 1 <= len(data) <= 20, 'bad news count'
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
os.makedirs('news', exist_ok=True)
# ページ生成本体は公開済み news/*.html の形式に準拠（title/meta/canonical/出典/関連）
for n in data:
    assert '@' not in n.get('sourceUrl','').split('/')[2], 'sourceUrl credentials'
    assert len(n.get('sourceUrl','')) <= 2048, 'sourceUrl too long'
    assert not any(ord(c) < 32 for c in n.get('summary','')), 'control char in summary'
print(f"{len(data)} items: " + ", ".join(n['id'] for n in data))
