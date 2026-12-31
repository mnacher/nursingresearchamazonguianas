"""Step 1. Merge the four exports, remove duplicates and screen.

Order: OpenAlex, PubMed, LILACS/BDENF, SciELO. Duplicate = same PMID, DOI (without the doi.org prefix) or
normalised title (80 characters) plus year. Output: work/screened.pkl, results/tables/flow_rebuilt.csv
"""
import json, re, pandas as pd
from config import RAW, WORK, TAB
import common as C
from rules import geo, norm

GUIANAS = {'GF', 'SR', 'GY'}

def openalex():
    out = []
    for f in sorted(RAW.glob('nursing_openalex_part*.jsonl')):
        for l in open(f, encoding='utf-8'):
            if l.strip(): out.append(json.loads(l))
    return out

def screen(r):
    oa = r['source'] == 'OpenAlex'
    desc = '' if oa else r.get('desc', '')
    terr, generic, noise, _ = geo(dict(title=r['title'], title2=r.get('title2', ''), abstract=r['abstract'], kw=desc, mesh=''))
    title = norm(r['title'] + ' ' + (r.get('title2') or '')); ab = norm(r['abstract']); aff = norm(r['affiliations'])
    in_field = r.get('field') == 'Nursing'
    term = bool(C.NURS_TXT.search(title)) or len(C.NURS_TXT.findall(ab)) >= 2 or bool(C.NURS_DESC.search(norm(desc)))
    school = bool(C.NURS_AFF.search(aff))
    regional = (bool(C.REG_AFF.search(aff)) and not re.search('portugal|leiria', aff)) or bool(set(r.get('countries', '').split(';')) & GUIANAS)
    t = norm(r['title']).strip()
    front = bool(C.JUNK.search(t)) or bool(re.search(r'journal of nursing$|\bindex \d{4}', t))
    ecology = not oa and bool(C.ECO.search(title)) and not C.NURS_TXT.search(title)
    place = bool(terr) or generic
    inc = (term or in_field or school) and (place or regional) and not (noise or front or ecology) and bool(r['title'])
    if r.get('carried'):          # part 2 of the OpenAlex download is lost: decision carried over, see README
        inc, place, terr = True, True, set(r['territories'].split(';')) - {''}
    return dict(included=inc, nursing_term=term, nursing_field=in_field, nursing_school=school, place_in_text=place, regional_author=regional,
                territories=';'.join(sorted(terr)), noise=noise, front=front, ecology=ecology)

if __name__ == '__main__':
    P, D, T, rows, flow = set(), set(), set(), [], []
    for name, recs in [('OpenAlex', openalex()), ('PubMed', C.parse_medline(RAW / 'nursing_pubmed.txt')),
                       ('LILACS/BDENF', C.parse_ris(RAW / 'nursing_lilacs_bdenf.ris', 'LILACS/BDENF')), ('SciELO', C.parse_ris(RAW / 'nursing_scielo.ris', 'SciELO'))]:
        dup = 0; new = []
        for r in recs:
            r['source'] = name; k = C.tkey(r['title'], r['year']); p = str(r.get('pmid') or '')
            d = re.sub(r'^https?://(dx\.)?doi\.org/', '', (r.get('doi') or '').strip().lower())
            isdup = name != 'OpenAlex' and ((p and p in P) or (d and d in D) or k in T)
            if p: P.add(p)
            if d: D.add(d)
            T.add(k)
            if isdup: dup += 1
            else: new.append({**r, 'key': k, **screen(r)})
        x = pd.DataFrame(new)
        if name == 'OpenAlex':    # duplicate titles in the same year within OpenAlex: first one kept
            i = x[x.included & (x.carried != True)].index if 'carried' in x else x[x.included].index
            x.loc[[j for j, q in zip(i, x.loc[i, 'key'].duplicated()) if q], 'included'] = False
        rows.append(x); flow.append(dict(source=name, retrieved=len(recs), duplicates=dup, screened=len(x), included=int(x.included.sum())))
    f = pd.DataFrame(flow); f.loc[len(f)] = ['Total', *f.iloc[:, 1:].sum()]
    f.to_csv(TAB / 'flow_rebuilt.csv', index=False); print(f.to_string(index=False))
    pd.concat(rows, ignore_index=True).to_pickle(WORK / 'screened.pkl')
