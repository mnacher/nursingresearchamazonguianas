"""Step 5. Compare the rebuilt pipeline with Supplementary Data S1 (needs step 2 run with --corpus draft)."""
import pandas as pd
from sklearn.metrics import cohen_kappa_score as kappa
from config import WORK, S1, TAB
from coding import DIMS, CHAL
s = pd.read_excel(S1, sheet_name=None, keep_default_na=False, na_values=[''])
R, X, D = s['Retained'], s['Excluded'], s['Duplicates']
scr = pd.read_pickle(WORK / 'screened.pkl'); d = pd.read_pickle(WORK / 'coded.pkl'); key = lambda x: set(zip(x.source, x.id))
rows = [('Retained in draft', len(R)), ('Retained by rebuilt step 1', int(scr.included.sum())), ('Retained by both', len(key(R) & key(scr[scr.included]))),
        ('In draft only', len(key(R) - key(scr[scr.included]))), ('  of which removed as duplicates by the rebuilt rule', len(key(R) - key(scr))), ('In rebuilt only', len(key(scr[scr.included]) - key(R)))]
pd.DataFrame(rows, columns=['check', 'records']).to_csv(TAB / 'check_screening.csv', index=False); print(*rows, sep='\n')
m = d.merge(R, on=['source', 'id'], suffixes=('', '_s')); out = []
def add(n, a, b): out.append((n, len(a), round(100 * (a == b).mean(), 1), round(kappa(a, b), 3)))
add('main theme', m.main_theme, m.main_theme_s)
st = lambda c: c.fillna('').map(lambda x: ';'.join(sorted(y.strip() for y in str(x).split(';') if y.strip())))
add('territories studied', st(m.territories_final), st(m.territories_studied))
for k in DIMS: add('dim: ' + k, m[k].astype(int), m['dim: ' + k])
for k in CHAL + ['Any Amazon-specific challenge']: add('challenge: ' + k, m[k].astype(int), m['challenge: ' + k])
add('nephrology subset', m.nephrology.astype(int), m.nephrology_subset); add('inclusion on nursing', m.route, m.inclusion_on_nursing); add('PubMed indexed', m.pubmed, m.pubmed_indexed)
add('collaboration type', m.collaboration.fillna('none'), m.collaboration_s.fillna('none'))
for a, b in [('first_reg', 'first_author_in_region'), ('first_school', 'first_author_nursing_school'), ('last_school', 'last_author_nursing_school')]:
    q = m[m[a].notna() & m[b].notna()]; add(b + ' (known in both)', q[a].astype(int), q[b].astype(int))
o = pd.DataFrame(out, columns=['variable', 'records', 'agreement %', 'kappa']); o.to_csv(TAB / 'check_coding.csv', index=False); print(o.to_string(index=False))
