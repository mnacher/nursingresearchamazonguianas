"""Step 2. Code the retained records: theme, territories, dimensions, challenges, affiliations, collaboration, nephrology.

--corpus draft (default): the 9,545 records of the manuscript draft (identifiers in Supplementary Data S1)
--corpus rebuilt: the records retained by step 1
Output: work/coded.pkl
"""
import argparse, re, pandas as pd
from config import WORK, S1, STATES, period
import common as C
from rules import norm
from coding import RX, CHAL
from themes import main_theme
from affiliations import units, authors, collaboration, SCHOOL, REGIONAL

AFF_TERR = {'AM': 'Amazonas', 'PA': 'Para', 'AP': 'Amapa', 'RR': 'Roraima', 'RO': 'Rondonia', 'AC': 'Acre', 'MT': 'Mato Grosso', 'MA': 'Maranhao',
            'TO': 'Tocantins', 'GF': 'GF', 'SR': 'SR', 'GY': 'GY'}
AND_, GUI = {'PE', 'CO', 'EC', 'BO', 'VE'}, {'GF', 'SR', 'GY'}
LAB = re.compile(r'\b(?:rats?|ratos?|mice|mouse|camundongos?|wistar|extract|extrato|in vitro|dogs?|caes|cats?|bovin|veterin|canin|felin)\b')

def code(r):
    title, ab = r['title'], r['abstract'] or ''
    text = norm(title + ' . ' + ab)
    o = {k: bool(rx.search(text)) for k, rx in RX.items()}
    o['Any Amazon-specific challenge'] = any(o[k] for k in CHAL)
    o['main_theme'] = main_theme(title, ab)
    A = [a for a in authors(r['affiliations'], r['source'])]
    U = [units(a) for a in A]; u = {x for y in U for x in y}
    known = bool(u)
    o['units'] = ';'.join(sorted(u)); o['collaboration'] = collaboration(u)
    o['first_unit'] = U[0][0] if known and U[0] else None
    o['first_reg'] = None if not o['first_unit'] else o['first_unit'] in REGIONAL
    o['any_reg'] = any(x in REGIONAL for x in u)
    has = lambda a: bool(a.strip())
    o['first_school'] = bool(SCHOOL.search(norm(A[0]))) if has(A[0]) else None
    o['last_school'] = bool(SCHOOL.search(norm(A[-1]))) if len(A) > 1 and has(A[-1]) else None
    t = {STATES.get(x, x) for x in r['territories'].split(';') if x and x != 'BR:unspecified'}
    if not t: t = {STATES.get(x, x) for x in C.terr_final(pd.Series({'territories': '', 'affiliations': r['affiliations'], 'countries': r.get('countries') or ''})).split(';') if x}
    o['territories_final'] = ';'.join(sorted(t))
    o['groups'] = ';'.join(sorted({'Andean Amazon' if x in AND_ else 'Guianas' if x in GUI else 'Brazilian Amazon' for x in t}))
    k = C.KIDNEY_S; tt, aa = norm(title), norm(ab)
    o['nephrology'] = (bool(k.search(tt)) or len(k.findall(aa)) >= (3 if r['source'] == 'OpenAlex' else 2)) and not LAB.search(tt)
    return o

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--corpus', choices=['draft', 'rebuilt'], default='draft'); a = ap.parse_args()
    d = pd.read_pickle(WORK / 'screened.pkl')
    if a.corpus == 'draft':
        # step 1 also drops duplicates the draft kept; those are re-read from the exports
        ids = pd.read_excel(S1, sheet_name='Retained', usecols=['source', 'id'])
        from importlib import import_module; M = import_module('01_merge_screen')
        from config import RAW
        pool = d.to_dict('records'); have = {(r['source'], r['id']) for r in pool}
        for s, rec in [('PubMed', C.parse_medline(RAW / 'nursing_pubmed.txt')), ('LILACS/BDENF', C.parse_ris(RAW / 'nursing_lilacs_bdenf.ris', 'LILACS/BDENF')), ('SciELO', C.parse_ris(RAW / 'nursing_scielo.ris', 'SciELO'))]:
            pool += [{**r, **M.screen(r)} for r in rec if (s, r['id']) not in have and not have.add((s, r['id']))]
        d = ids.merge(pd.DataFrame(pool), on=['source', 'id'], how='left', validate='1:1')
        assert d.title.notna().all()
    else: d = d[d.included].reset_index(drop=True)
    for c in ('abstract', 'affiliations', 'territories', 'countries', 'title'): d[c] = d[c].fillna('')
    d = pd.concat([d, pd.DataFrame([code(r) for r in d.to_dict('records')])], axis=1)
    d['year'] = pd.to_numeric(d.year); d['period'] = d.year.map(period)
    d['pubmed'] = d.pmid.fillna('').astype(str).str.len().gt(0).astype(int)
    d['route'] = ['both' if (t or f) and s else 'nurse author' if s else 'nursing topic' for t, f, s in zip(d.nursing_term, d.nursing_field, d.nursing_school)]
    d.to_pickle(WORK / 'coded.pkl'); print(a.corpus, len(d), 'records coded; nephrology', int(d.nephrology.sum()))
