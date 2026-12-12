"""Merge a manual ACM Digital Library export into the search (see ACM_MANUAL.md).

  python3 merge_acm.py ../acm/acm-S1.bib ../acm/acm-S2.bib ../acm/acm-S3.bib

The search id (S1-S3, or q1-q3) is taken from each file name. Several files per search (one per
year range) are allowed. For each file the script checks that the export is a faithful run of its
query: it re-applies the query's concept blocks to title, abstract and keywords, and it flags an
export of exactly 1,000 records as probably capped. Exit code 1 if a file looks wrong (fewer than
80% of its records satisfy the query, or a likely cap), and nothing is written.

Otherwise it removes records already found in Scopus or IEEE Xplore (by DOI, then by normalised
title) and writes acm_new.csv with the records that still need screening. Screened records are
added to screen.py by hand.
"""
import csv, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from queries import SEARCHES  # noqa: E402

norm = lambda t: re.sub(r'[^a-z0-9]+', ' ', (t or '').lower()).strip()
CAP = 1000


def entries(text):
    for m in re.finditer(r'@\w+\s*\{\s*([^,]+),(.*?)\n\}', text, re.S):
        yield {k.lower(): re.sub(r'\s+', ' ', v).strip()
               for k, v in re.findall(r'(\w+)\s*=\s*\{((?:[^{}]|\{[^{}]*\})*)\}', m.group(2))}


def term_re(t):
    t = re.escape(t.strip('"').lower()).replace(r'\*', r'\w*')
    return re.compile(r'(?<!\w)' + t + r'(?!\w)')


def matches(e, sid):
    text = ' '.join(e.get(k, '') for k in ('title', 'abstract', 'keywords')).lower()
    return all(any(term_re(t).search(text) for t in block) for block in SEARCHES[sid])


def main(paths):
    recs = list(csv.DictReader(open(HERE / 'records.csv')))
    dois = {r['doi'].lower() for r in recs if r['doi']}
    titles = {norm(r['title']) for r in recs}
    loaded, bad = [], False
    for p in paths:
        m = re.search(r'[SsQq](\d)', Path(p).stem)
        sid = f'S{m.group(1)}' if m else None
        if sid not in SEARCHES:
            sys.exit(f'{p}: cannot tell the search id from the file name')
        es = list(entries(Path(p).read_text(encoding='utf-8', errors='replace')))
        ok = sum(matches(e, sid) for e in es)
        share = ok / len(es) if es else 0
        warn = []
        if share < 0.8:
            warn.append(f'only {share:.0%} satisfy {sid}: the query was probably not applied as written')
        if len(es) == CAP:
            warn.append(f'exactly {CAP} records: probably the export cap; split the search by year')
        print(f'{p}: {sid}, {len(es)} records, {ok} satisfy the query' + ('; ' + '; '.join(warn) if warn else ''))
        bad |= bool(warn)
        loaded += [(sid, e) for e in es if matches(e, sid)]
    if bad:
        sys.exit('not merged: fix the exports listed above (see ACM_MANUAL.md)')
    seen, new = set(), []
    for sid, e in loaded:
        doi = e.get('doi', '').lower()
        title = e.get('title', '').replace('{', '').replace('}', '')
        key = doi or norm(title)
        if key in seen or (doi and doi in dois) or norm(title) in titles:
            continue
        seen.add(key)
        new.append({'search': sid, 'title': title, 'year': e.get('year', ''), 'doi': e.get('doi', ''),
                    'venue': e.get('booktitle') or e.get('journal', ''), 'abstract': e.get('abstract', '')})
    with open(HERE / 'acm_new.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['search', 'title', 'year', 'doi', 'venue', 'abstract'])
        w.writeheader(); w.writerows(new)
    print(f'{len(loaded)} records satisfy their query; {len(new)} not already in records.csv -> acm_new.csv')


if __name__ == '__main__':
    main(sys.argv[1:])
