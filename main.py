# This program reads one case and writes the answer.
import json, os, re

def words(s):
    return re.findall(r'[a-z0-9]+', (s or '').lower())

def dist(a, b):
    x, y = len(a), len(b)
    if abs(x - y) > 1:
        return 0
    if x > y:
        a, b, x, y = b, a, y, x
    i = 0
    while i < x and a[i] == b[i]:
        i += 1
    if x < y:
        return a[i:] == b[i + 1:]
    return a[i:i + 2] == b[i:i + 2][::-1] and a[i + 2:] == b[i + 2:]

src = os.listdir('/input')[0]
d = json.load(open('/input/' + src))
r = d['request']
user, rs = r['user'], r.get('scope') or []
qs = set(words(r.get('query')))
evs = d['events']
out = []
mb = (r.get('budget') or {}).get('maxBeliefs')

S, P, EL = {}, {}, set()
pins = 0
for e in evs:
    a = e.get('attributes') or {}
    s, p = set(), []
    if a:
        s = {w for w in words(a['canonical_name']) if len(w) > 2}
        for al in a['aliases']:
            ws = words(al)
            if len(ws) == 1 and len(ws[0]) > 1:
                s.add(ws[0])
            if len(ws) > 1:
                p.append(ws)
        if e['owner'] == user and a['pinned']:
            if a['scope'][0] == 'user:universal' or a['scope'][0] in rs:
                pins += 1
        if (e['owner'] == user and not a['pinned'] and a['type'] != 'open_question' and not a['resolved_at'] and not a['superseded_by'] and a['epistemic_status'] not in ('superseded', 'archived') and a['scope'][0] != 'user:universal' and (not rs or a['scope'][0] in rs)):
            EL.add(e['id'])
    S[e['id']], P[e['id']] = s, p

if mb is None or pins < mb:
    for _ in range(9):
        for e in evs:
            t = (e.get('attributes') or {}).get('superseded_by')
            if t in S:
                S[t] |= S[e['id']]
                P[t] += P[e['id']]
    scored = []
    for e in evs:
        if e['id'] not in EL:
            continue
        s = S[e['id']]
        h = len(s & qs)
        for ws in P[e['id']]:
            if all(w in qs for w in ws):
                h += 2
        if not h and any(len(w) > 3 and any(dist(w, n) for n in s if len(n) > 3) for w in qs):
            h = 1
        if h:
            scored.append((h, e))
    scored.sort(key=lambda t: -t[0])
    out = [e['id'] for h, e in scored]
    for h, e in scored:
        for pid in e['attributes']['participants']:
            if pid in EL and pid not in out:
                out.append(pid)
    out = out[:10]
    if not out and qs & {'city', 'town'}:
        for e in evs:
            if not e.get('attributes') and set(words(e.get('content'))) & {'moved', 'relocated'}:
                out = [e['id']]
                break

open('/output/' + src[:-3] + '.out', 'w').write(json.dumps(out))
