"""Stage-1 lexical pre-screen of records.csv for the three positioning claims (sec:positioning).

C1 epistemic separation: an LLM agent's state marks elements as observed vs conjectured
   (hypothesis, belief, inference), or keeps checked facts apart from hypotheses.
C2 reset with per-part semantics: an LLM agent clears, resets, prunes, masks, evicts or
   compresses its context and states what survives.
C3 controlled comparison of context policies: a study that compares context/memory policies
   (when to clear, what to keep) within one implementation.

A record passes for a claim if its title+abstract matches the claim's cue pattern. Records that
pass any claim go to full reading (screening.csv); a seeded random sample of the rest is read too,
to estimate what the pre-screen misses. Output: prescreen.csv (all records, flags per claim).
"""
import csv, random, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
W = r'[\w\-]*'
CUE = {
    'C1': re.compile(
        r'epistemic|conjectur|belief[ -](state|tracking|revision|update)|truth maintenance|provenance'
        r'|hypothes' + W + r'.{0,80}\b(observ|evidence|fact|verif)'
        r'|\b(observ|evidence|fact)' + W + r'.{0,80}hypothes'
        r'|(facts?|observations?)\W+(and|from|vs\.?|versus|or)\W+(beliefs?|inferences?|assumptions?|speculat)', re.I | re.S),
    'C2': re.compile(
        r'\breset|\bclear(s|ing|ed)?\b.{0,30}\b(context|history|memory|dialogue|conversation)'
        r'|\bprun' + W + r'.{0,40}(context|history|memory|trajector|observation)'
        r'|(context|history|memory|observation)' + W + r'.{0,30}\bprun'
        r'|mask' + W + r'.{0,30}observation|observation' + W + r'.{0,30}mask'
        r'|forget|\bevict|truncat' + W + r'.{0,30}(context|history)'
        r'|(compress|summari[sz]|condens)' + W + r'.{0,40}(context|history|memory|trajector|observation|interaction)'
        r'|(context|history|memory|trajector|observation|interaction)' + W + r'.{0,30}(compress|summari[sz]|condens|distill)'
        r'|(hierarchical|episodic|working|short-term|long-term|external|structured) memory|memory (mechanism|architecture|module|system)'
        r'|context (management|engineering)|working memory|memory management|\brestart|fresh context', re.I | re.S),
    'C3': re.compile(
        r'ablat|controlled (study|experiment|comparison)|(we|this paper|this study) (compare|investigate|study|analy[sz]e|examine)'
        r'|empirical (study|analysis|evaluation)|systematic(ally)? (study|compar|evaluat)|trade-?off', re.I),
}


def main():
    recs = list(csv.DictReader(open(HERE / 'records.csv')))
    rows = []
    for r in recs:
        text = r['title'] + ' . ' + r['abstract']
        f = {c: bool(p.search(text)) for c, p in CUE.items()}
        # C3 is only meaningful for a study of context policies: require a C2 cue as well.
        f['C3'] = f['C3'] and f['C2']
        rows.append({**{k: r[k] for k in ('rid', 'title', 'year', 'venue', 'doi', 'dbs', 'searches', 'abstract_source')},
                     'C1': int(f['C1']), 'C2': int(f['C2']), 'C3': int(f['C3']),
                     'read': int(f['C1'] or f['C2'])})
    rnd = random.Random(20261207)  # v2 pre-screen; v1 sample (seed 20261206) in prescreen_v1.csv
    rest = [r for r in rows if not r['read']]
    for r in rnd.sample(rest, min(100, len(rest))):
        r['read'] = 2  # sampled from the records the pre-screen rejected
    with open(HERE / 'prescreen.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    n = lambda k: sum(r[k] for r in rows)
    print(f"records {len(rows)}; C1 {n('C1')}; C2 {n('C2')}; C3 {n('C3')}; "
          f"to read {sum(r['read'] == 1 for r in rows)} + sample {sum(r['read'] == 2 for r in rows)} of {len(rest)} rejected")


if __name__ == '__main__':
    main()
