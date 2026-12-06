#!/usr/bin/env python3
"""Weekly watch of the official pages the routeing rules were taken from (routeing/sources.json): fetch each page
openly (plain GET with an honest User-Agent; nothing behind sign-ins, no bypassing), hash its text and flag the entries
it covers when it changes. -> routeing/watch.json. A page that cannot be fetched is reported as unreachable and keeps
its last hash (an unreachable page is not a change)."""
import hashlib, html, json, os, re, time, urllib.request
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
S = json.load(open(os.path.join(ROOT, 'routeing', 'sources.json'), encoding='utf-8'))['sources']
WP = os.path.join(ROOT, 'routeing', 'watch.json')
W = json.load(open(WP, encoding='utf-8')) if os.path.exists(WP) else {'sources': {}}
UA = 'TaskForceSupreme-data/0.2 (+https://github.com/Purpledevil75/Task-Force-Supreme-data; weekly check of official routeing pages)'
today = time.strftime('%Y-%m-%d', time.gmtime())

def norm(b, ct):
    if b[:4] == b'%PDF' or 'pdf' in ct: return b          # PDFs: the bytes
    t = b.decode('utf-8', 'replace')
    t = re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>', ' ', t); t = re.sub(r'(?s)<!--.*?-->', ' ', t)
    t = re.sub(r'(?s)<[^>]+>', ' ', t); t = html.unescape(t)
    t = re.sub(r'\b\d{1,2}[:.]\d{2}(:\d{2})?\b', ' ', t)   # clock times, counters
    return re.sub(r'\s+', ' ', t).strip().encode('utf-8')

for s in S:
    prev = W['sources'].get(s['id'], {}); rec = dict(prev, url=s['url'], covers=s['covers'], note=s.get('note', ''), tried=today)
    try:
        req = urllib.request.Request(s['url'], headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=60) as r: body = r.read(); ct = r.headers.get('Content-Type', '')
        h = hashlib.sha256(norm(body, ct)).hexdigest()
        if prev.get('sha256') and prev['sha256'] != h: rec['changed'] = today
        rec.update(sha256=h, ok=today, status='ok'); rec.setdefault('since', today)
        print('ok  ', s['id'], 'CHANGED' if rec.get('changed') == today else '')
    except Exception as e:
        rec['status'] = 'unreachable: ' + str(e)[:80]; print('fail', s['id'], str(e)[:80])
    W['sources'][s['id']] = rec
    time.sleep(3)
W['updated'] = today
json.dump(W, open(WP, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
