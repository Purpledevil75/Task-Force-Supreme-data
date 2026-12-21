#!/usr/bin/env python3
"""Maritime news feed for the app: public RSS/Atom feeds → news/news.json.
Keeps title, link, source, date, the feed's own description cut to ~280 characters, and topic tags. Never fetches the
articles themselves. If GEMINI_API_KEY is set, adds a one-sentence neutral summary per new item in English, Russian and
Ukrainian, written by Gemini from the title and the feed description only (cached in news/sum.json so each item is
summarised once); without the key, or when Gemini fails, the app shows the feed description.
Standard library only."""
import email.utils, hashlib, html, json, os, re, sys, time, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FEEDS = json.load(open(os.path.join(ROOT, 'tools', 'news', 'feeds.json')))['feeds']
OUT, SUM = os.path.join(ROOT, 'news', 'news.json'), os.path.join(ROOT, 'news', 'sum.json')
DAYS, PER_FEED, TOTAL, ANN = 14, 40, 300, 280
TOTAL_SPORT, DAYS_SPORT = 150, 4   # sport: the latest only (feeds with "cat": "sport")
UA = 'TaskForceSupreme-news/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)'
TAGS = [  # topic: keywords (lower case, matched on word starts in title + description)
    ('regulation', ['imo adopt', 'imo council', 'imo sub-committee', 'marpol', 'solas', 'stcw', 'regulation', 'mepc', 'msc ', 'amendment', 'entry into force', 'cii', 'eexi', 'eu ets', 'fueleu', 'ism code', 'imdg', 'ballast water']),
    ('security', ['piracy', 'pirate', 'houthi', 'red sea', 'attack', 'hijack', 'boarded', 'ukmto', 'armed robbery', 'gulf of guinea', 'strait of hormuz', 'missile', 'drone', 'seized']),
    ('casualty', ['collision', 'grounding', 'aground', 'fire on', 'explosion', 'sank', 'sinking', 'capsiz', 'man overboard', 'casualty', 'allision', 'abandon', 'rescue', 'missing seafarer', 'dead', 'killed', 'injur']),
    ('crew', ['seafarer', 'crew change', 'crew ', 'mlc', 'wages', 'abandonment', 'mental health', 'shore leave', 'training', 'cadet']),
    ('psc', ['port state control', 'psc ', 'detention', 'detained', 'paris mou', 'tokyo mou', 'uscg', 'inspection campaign', 'cic ']),
    ('weather', ['typhoon', 'hurricane', 'cyclone', 'storm', 'ice ', 'fog', 'heavy weather']),
    ('ports', ['port of', 'terminal', 'congestion', 'canal', 'suez', 'panama canal', 'bosphorus', 'strike']),
    ('market', ['freight rate', 'charter', 'baltic dry', 'bdi', 'newbuild', 'orderbook', 'scrapping', 'demolition', 'tanker market', 'container rates']),
]
SPORT_TAGS = [
    ('football', ['football', 'soccer', 'premier league', 'champions league', 'la liga', 'serie a', 'bundesliga', 'uefa', 'fifa', 'world cup', ' fc ', 'goal']),
    ('tennis', ['tennis', 'atp', 'wta', 'wimbledon', 'grand slam', 'australian open', 'us open', 'roland']),
    ('motorsport', ['formula 1', 'formula one', ' f1 ', 'grand prix', 'motogp', 'nascar', 'rally']),
    ('basketball', ['nba', 'basketball', 'euroleague']),
    ('fight', ['boxing', 'ufc', 'mma', 'heavyweight', 'fight']),
    ('other', ['cricket', 'rugby', 'golf', 'cycling', 'nfl', 'nhl', 'mlb', 'athletics', 'olympic', 'biathlon', 'ski']),
]
strip = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/rss+xml, application/atom+xml, application/xml, text/xml'})
    with urllib.request.urlopen(req, timeout=30) as r: return r.read()

def date_of(s):
    if not s: return None
    s = s.strip()
    try: return email.utils.parsedate_to_datetime(s).astimezone(timezone.utc)
    except Exception: pass
    try: return datetime.fromisoformat(s.replace('Z', '+00:00')).astimezone(timezone.utc)
    except Exception: return None

def cut(s, n=ANN):
    if len(s) <= n: return s
    s = s[:n].rsplit(' ', 1)[0].rstrip(' ,.;:—-'); return s + '…'

def tags_of(text, sport=False):
    t = ' ' + text.lower() + ' '
    return [k for k, words in (SPORT_TAGS if sport else TAGS) if any(w in t for w in words)]

def parse(raw, feed):
    root = ET.fromstring(raw); out = []
    loc = lambda e: e.tag.rsplit('}', 1)[-1]
    items = [e for e in root.iter() if loc(e) in ('item', 'entry')]
    for it in items[:PER_FEED]:
        f = {}
        for c in it:
            n = loc(c)
            if n == 'link': f.setdefault('link', (c.text or '').strip() or c.get('href', ''))
            elif n in ('title', 'description', 'summary', 'pubDate', 'published', 'updated', 'date'): f.setdefault(n, c.text or '')
            elif n == 'encoded' and 'description' not in f: f['description'] = c.text or ''
        link, title = f.get('link', '').strip(), strip(f.get('title'))
        d = date_of(f.get('pubDate') or f.get('published') or f.get('updated') or f.get('date'))
        if not link.startswith('http') or not title or not d: continue
        desc = strip(f.get('description') or f.get('summary'))
        if desc.lower().startswith(title.lower()): desc = desc[len(title):].lstrip(' :-—')
        desc = re.sub(r'\s*(The post .*? appeared first on .*|Read more.*|Continue reading.*)$', '', desc)
        sp = feed.get('cat') == 'sport'
        out.append({'t': cut(title, 200), 'u': link, 's': feed['id'], 'd': d.strftime('%Y-%m-%dT%H:%MZ'), 'a': cut(desc), 'g': tags_of(title + ' ' + desc, sp), **({'c': 'sport'} if sp else {})})
    return out

def gemini(items, cache):
    key, model = os.environ.get('GEMINI_API_KEY', '').strip(), (os.environ.get('GEMINI_MODEL') or 'gemini-2.5-flash').strip()
    if not key: return 0
    todo = [it for it in items if it.get('c') != 'sport' and hashlib.sha1(it['u'].encode()).hexdigest()[:16] not in cache][:120]
    done = 0
    for i in range(0, len(todo), 20):
        batch = todo[i:i + 20]
        prompt = ('You write neutral one-sentence summaries of maritime news for ship officers. For each item use ONLY its title and '
                  'description below; do not add facts, opinions or numbers that are not there; if the description says too little, '
                  'summarise the title. Answer as a JSON array of objects {"i": index, "en": "...", "ru": "...", "uk": "..."}, each '
                  'summary at most 30 words.\n\n' + '\n'.join(f'{j}. {it["t"]} — {it["a"]}' for j, it in enumerate(batch)))
        body = json.dumps({'contents': [{'parts': [{'text': prompt}]}], 'generationConfig': {'responseMimeType': 'application/json', 'temperature': 0.2}}).encode()
        url = f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'
        try:
            req = urllib.request.Request(url, data=body, headers={'Content-Type': 'application/json', 'x-goog-api-key': key})
            with urllib.request.urlopen(req, timeout=90) as r: res = json.load(r)
            arr = json.loads(res['candidates'][0]['content']['parts'][0]['text'])
            for o in arr:
                j = int(o.get('i', -1))
                if 0 <= j < len(batch) and all(isinstance(o.get(k), str) and o[k].strip() for k in ('en', 'ru', 'uk')):
                    cache[hashlib.sha1(batch[j]['u'].encode()).hexdigest()[:16]] = {k: cut(o[k].strip(), 300) for k in ('en', 'ru', 'uk')}; done += 1
        except Exception as e:
            print('gemini:', type(e).__name__, str(e)[:200]); break
        time.sleep(5)   # free tier: a few requests a minute
    return done

def main():
    now = datetime.now(timezone.utc); since = now - timedelta(days=DAYS)
    items, report = [], {}
    for f in FEEDS:
        try:
            got = parse(get(f['url']), f); items += got; report[f['id']] = len(got)
        except Exception as e:
            report[f['id']] = 'error: ' + type(e).__name__ + ' ' + str(e)[:120]
        print(f['id'], report[f['id']])
    seen, keep, sport = set(), [], []
    for it in sorted(items, key=lambda x: x['d'], reverse=True):
        k = re.sub(r'[?#].*$', '', it['u']).rstrip('/'); sp = it.get('c') == 'sport'
        lo = (now - timedelta(days=DAYS_SPORT) if sp else since).strftime('%Y-%m-%dT%H:%MZ')
        if k in seen or it['d'] < lo or it['d'] > (now + timedelta(hours=6)).strftime('%Y-%m-%dT%H:%MZ'): continue
        seen.add(k); (sport if sp else keep).append(it)
    keep = keep[:TOTAL] + sport[:TOTAL_SPORT]
    cache = json.load(open(SUM)) if os.path.exists(SUM) else {}
    n = gemini(keep, cache)
    live = {hashlib.sha1(it['u'].encode()).hexdigest()[:16] for it in keep}
    cache = {k: v for k, v in cache.items() if k in live}
    for it in keep:
        s = cache.get(hashlib.sha1(it['u'].encode()).hexdigest()[:16])
        if s: it['sum'] = s
    old = json.load(open(OUT)) if os.path.exists(OUT) else {}
    changed = [x['u'] for x in old.get('items', [])] != [x['u'] for x in keep] or n > 0
    doc = {'updated': now.strftime('%Y-%m-%dT%H:%MZ') if changed else old.get('updated'), 'sources': {f['id']: f['name'] for f in FEEDS},
           'report': report, 'note': 'Headlines and short feed descriptions from public RSS feeds; summaries (sum) written by Gemini from those only. Open the link for the full article.',
           'items': keep}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    if changed:
        json.dump(doc, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        json.dump(cache, open(SUM, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump({'changed': changed, 'items': len(keep), 'summarised': n, 'report': report}, open('/tmp/news_summary.json', 'w'))
    print('items', len(keep), 'new summaries', n, 'changed', changed)
    if not keep: sys.exit('no items from any feed')

if __name__ == '__main__': main()
