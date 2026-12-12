"""Run the pre-specified searches (queries.py) on Scopus and IEEE Xplore.

Keys are read from the environment (ELS_KEY, IEEE_KEY) and never written to disk.
Outputs, all relative to this directory:
  raw/<db>_<sid>_p<n>.json   raw API pages (request URLs without keys)
  search_log.csv             date, database, search, query string, total hits, retrieved
  records.csv                deduplicated records (DOI, else normalised title), with the
                             searches and databases that returned each record
Abstracts: IEEE returns them; Scopus does not under this key's entitlement, so Scopus-only
records get the OpenAlex abstract by DOI (column abstract_source).
"""
import csv, datetime, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

import queries as Q

HERE = Path(__file__).resolve().parent
RAW = HERE / 'raw'
UA = {'User-Agent': 'lit-search-client/1.0'}


def get(url, headers=None, tries=3):
    for k in range(tries):
        req = urllib.request.Request(url, headers={**UA, **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and k < tries - 1:
                time.sleep(3 * (k + 1)); continue
            raise
        except urllib.error.URLError:
            if k < tries - 1:
                time.sleep(3 * (k + 1)); continue
            raise


def scopus(sid, key):
    q = Q.scopus(sid); recs = []; start = 0; total = None; page = 0
    while total is None or start < total:
        params = {'query': q, 'count': 25, 'start': start,
                  'field': 'dc:title,prism:doi,prism:publicationName,prism:coverDate,dc:creator,subtypeDescription,eid,authkeywords'}
        d = get('https://api.elsevier.com/content/search/scopus?' + urllib.parse.urlencode(params),
                {'Accept': 'application/json', 'X-ELS-APIKey': key})
        (RAW / f'scopus_{sid}_p{page}.json').write_text(json.dumps(d, indent=1))
        sr = d['search-results']; total = int(sr['opensearch:totalResults'])
        for e in sr.get('entry', []):
            if 'error' in e: continue
            recs.append({'db': 'Scopus', 'search': sid, 'title': e.get('dc:title', ''),
                         'doi': (e.get('prism:doi') or '').lower(), 'venue': e.get('prism:publicationName', ''),
                         'year': (e.get('prism:coverDate') or '')[:4], 'first_author': e.get('dc:creator', ''),
                         'type': e.get('subtypeDescription', ''), 'id': e.get('eid', ''),
                         'abstract': '', 'abstract_source': ''})
        start += 25; page += 1; time.sleep(0.3)
    return q, total, recs


def ieee(sid, key):
    q = Q.ieee(sid); recs = []; start = 1; total = None; page = 0
    while total is None or start <= total:
        params = {'querytext': q, 'max_records': 200, 'start_record': start,
                  'start_year': Q.YEARS[0], 'end_year': Q.YEARS[1]}
        d = get('https://ieeexploreapi.ieee.org/api/v1/search/articles?' +
                urllib.parse.urlencode({**params, 'apikey': key}))
        (RAW / f'ieee_{sid}_p{page}.json').write_text(json.dumps(d, indent=1))
        total = int(d.get('total_records', 0))
        for a in d.get('articles', []):
            au = (a.get('authors') or {}).get('authors') or [{}]
            recs.append({'db': 'IEEE', 'search': sid, 'title': a.get('title', ''),
                         'doi': (a.get('doi') or '').lower(), 'venue': a.get('publication_title', ''),
                         'year': str(a.get('publication_year', '')), 'first_author': au[0].get('full_name', ''),
                         'type': a.get('content_type', ''), 'id': str(a.get('article_number', '')),
                         'abstract': a.get('abstract', ''), 'abstract_source': 'IEEE' if a.get('abstract') else ''})
        start += 200; page += 1; time.sleep(0.5)
    return q, total, recs


def norm_title(t):
    return re.sub(r'[^a-z0-9]+', ' ', re.sub(r'<[^>]+>', '', t.lower())).strip()


def openalex_abstract(doi):
    try:
        d = get('https://api.openalex.org/works/doi:' + urllib.parse.quote(doi))
    except Exception:
        return ''
    inv = d.get('abstract_inverted_index') or {}
    pos = sorted((p, w) for w, ps in inv.items() for p in ps)
    return ' '.join(w for _, w in pos)


def main():
    RAW.mkdir(exist_ok=True)
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    log, allrecs = [], []
    for sid in Q.SEARCHES:
        for db, fn, key in (('Scopus', scopus, 'ELS_KEY'), ('IEEE', ieee, 'IEEE_KEY')):
            q, total, recs = fn(sid, os.environ[key])
            log.append({'date_utc': now, 'database': db, 'search': sid, 'query': q,
                        'years': f'{Q.YEARS[0]}-{Q.YEARS[1]}', 'total_hits': total, 'retrieved': len(recs)})
            allrecs += recs
            print(db, sid, total, len(recs), file=sys.stderr)
    with open(HERE / 'search_log.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(log[0])); w.writeheader(); w.writerows(log)

    merged = {}
    for r in allrecs:
        k = ('doi:' + r['doi']) if r['doi'] else ('t:' + norm_title(r['title']))
        tk = 't:' + norm_title(r['title'])
        # match by DOI, else by title (catches a DOI-less copy of a DOI record)
        hit = merged.get(k) or next((m for m in merged.values() if 't:' + norm_title(m['title']) == tk), None)
        if hit is None:
            merged[k] = {**r, 'searches': {r['search']}, 'dbs': {r['db']}}
        else:
            hit['searches'].add(r['search']); hit['dbs'].add(r['db'])
            if not hit['abstract'] and r['abstract']:
                hit['abstract'], hit['abstract_source'] = r['abstract'], r['abstract_source']
            if not hit['doi'] and r['doi']:
                hit['doi'] = r['doi']
    out = list(merged.values())
    for r in out:
        if not r['abstract'] and r['doi']:
            a = openalex_abstract(r['doi'])
            if a:
                r['abstract'], r['abstract_source'] = a, 'OpenAlex'
            time.sleep(0.15)
    out.sort(key=lambda r: (r['year'], r['title']))
    fields = ['rid', 'title', 'first_author', 'year', 'venue', 'type', 'doi', 'dbs', 'searches', 'abstract_source', 'abstract']
    with open(HERE / 'records.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for i, r in enumerate(out, 1):
            w.writerow({'rid': f'R{i:03d}', **{k: r[k] for k in fields[1:] if k not in ('dbs', 'searches')},
                        'dbs': ';'.join(sorted(r['dbs'])), 'searches': ';'.join(sorted(r['searches']))})
    print('records before dedup', len(allrecs), 'after', len(out), file=sys.stderr)


if __name__ == '__main__':
    main()
