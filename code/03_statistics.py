"""Step 3. Tables: themes, dimensions, challenges, leadership, collaboration, population rates, PubMed indexing, network.

--labels rebuilt (default): codes from step 2. --labels draft: codes stored in Supplementary Data S1.
"""
import argparse, itertools, collections, numpy as np, pandas as pd, statsmodels.formula.api as smf, statsmodels.api as sm
from scipy.stats import chi2_contingency
from config import WORK, TAB, S1, PERIODS, period
from coding import DIMS, CHAL
from themes import ORDER

POP = {'Roraima': 636303, 'Amazonas': 3941175, 'Acre': 830026, 'Amapa': 733508, 'Rondonia': 1581196, 'Para': 8120131, 'Tocantins': 1511460,
       'Mato Grosso': 3658813, 'Maranhao': 6776699, 'GY': 878674, 'GF': 288382, 'SR': 623164}
UNIT = {'Roraima': 'RR', 'Amazonas': 'AM', 'Acre': 'AC', 'Amapa': 'AP', 'Rondonia': 'RO', 'Para': 'PA', 'Tocantins': 'TO', 'Mato Grosso': 'MT', 'Maranhao': 'MA', 'GY': 'GY', 'GF': 'GF', 'SR': 'SR'}

def load(labels):
    d = pd.read_pickle(WORK / 'coded.pkl')
    if labels == 'rebuilt': return d
    s = pd.read_excel(S1, sheet_name='Retained', keep_default_na=False, na_values=[''])
    o = pd.DataFrame({'source': s.source, 'id': s.id, 'year': s.year, 'period': s.year.map(period), 'type': s.document_type, 'language': s.language, 'main_theme': s.main_theme,
                      'territories_final': s.territories_studied.fillna('').str.replace('; ', ';'), 'groups': s.territory_group.fillna('').str.replace('; ', ';'),
                      'route': s.inclusion_on_nursing, 'nephrology': s.nephrology_subset == 1, 'units': s.author_units_in_region.fillna('').str.replace('; ', ';'),
                      'collaboration': s.collaboration, 'pubmed': s.pubmed_indexed})
    for k in DIMS: o[k] = s['dim: ' + k] == 1
    for k in CHAL: o[k] = s['challenge: ' + k] == 1
    o['Any Amazon-specific challenge'] = s['challenge: Any Amazon-specific challenge'] == 1
    for a, b in [('first_school', 'first_author_nursing_school'), ('last_school', 'last_author_nursing_school'), ('first_reg', 'first_author_in_region')]:
        o[a] = s[b].map({1: True, 0: False}).astype(object).where(s[b].notna(), None)
    o['any_reg'] = s.any_author_in_region == 1
    return o

def trend(d, keys):
    rows = []
    for k in keys:
        y = d[k].astype(int); r = {'item': k, **{p: round(100 * y[d.period == p].mean(), 1) for p in PERIODS}, 'overall': round(100 * y.mean(), 1)}
        a, b = y[d.year < 2020], y[d.year >= 2020]; r['before 2020'], r['2020+'] = round(100 * a.mean(), 1), round(100 * b.mean(), 1)
        r['p'] = chi2_contingency([[a.sum(), len(a) - a.sum()], [b.sum(), len(b) - b.sum()]])[1]
        z = d.year >= 1990; m = sm.Logit(y[z], sm.add_constant((d.year[z] - 2015) / 10)).fit(disp=0); c = m.conf_int().loc['year']
        r['OR per decade'], r['lo'], r['hi'] = np.exp([m.params['year'], *c]).round(2); rows.append(r)
    return pd.DataFrame(rows)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--labels', choices=['draft', 'rebuilt'], default='rebuilt'); a = ap.parse_args()
    d = load(a.labels); T = TAB / a.labels; T.mkdir(exist_ok=True); save = lambda x, n: x.to_csv(T / n)
    save(pd.crosstab(d.period, d.main_theme).reindex(PERIODS)[ORDER], 'period_by_theme.csv')
    x = d.assign(territory=d.territories_final.str.split(';')).explode('territory').reset_index(drop=True); x = x[x.territory != '']
    save(pd.crosstab(x.territory, x.main_theme).reindex(columns=ORDER).assign(records=lambda t: t.sum(axis=1)).sort_values('records', ascending=False), 'territory_by_theme.csv')
    save(trend(d, DIMS).set_index('item'), 'dimensions_by_period.csv'); save(trend(d, CHAL + ['Any Amazon-specific challenge']).set_index('item'), 'challenges_by_period.csv')
    g = d.assign(g=d.groups.str.split(';')).explode('g').reset_index(drop=True); g = g[g.g != '']
    save((100 * g.groupby('g')[CHAL + ['Any Amazon-specific challenge']].mean()).round(1).T, 'challenges_by_territory_group.csv')
    save((100 * pd.crosstab(d.period, d.route, normalize='index')).round(1).reindex(PERIODS), 'route_by_period.csv')
    save((100 * pd.crosstab(d.period, d.collaboration, normalize='index')).round(1).reindex(PERIODS), 'collaboration_by_period.csv')
    save(pd.DataFrame({k: (100 * d[d[k].notna()].groupby('period')[k].apply(lambda s: s.astype(bool).mean())).round(1) for k in ('first_reg', 'first_school', 'last_school')}).reindex(PERIODS), 'leadership_by_period.csv')
    rows = []
    for t, n in POP.items():
        named = d[d.territories_final.str.split(';').map(lambda s: t in s)]; au = d.units.str.split(';').map(lambda s: UNIT[t] in s).sum()
        r = dict(territory=t, population=n, named=len(named), named_per_100k=round(1e5 * len(named) / n, 1), local_author=au, local_per_100k=round(1e5 * au / n, 1))
        if a.labels == 'rebuilt': k = named[named.first_unit.notna()]; r['first_author_local_pct'] = round(100 * (k.first_unit == UNIT[t]).mean())
        rows.append(r)
    save(pd.DataFrame(rows).set_index('territory'), 'population_rates.csv')
    z = d[d.type.eq('article') | d.source.isin(['LILACS/BDENF', 'SciELO', 'PubMed'])].copy() if a.labels == 'rebuilt' else d[d.type == 'article'].copy()
    z['lang'] = z.language.where(z.language.isin(['pt', 'en', 'es']), 'other')
    z['terr'] = z.groups.map(lambda s: 'Andean' if 'Andean' in s else 'Guianas' if 'Guianas' in s else 'Brazilian Amazon' if s else 'Not placed')
    m = smf.logit("pubmed ~ C(lang, Treatment('pt')) + C(terr, Treatment('Brazilian Amazon')) + C(period, Treatment('2020–2026')) + C(main_theme, Treatment('Other / general'))", z).fit(disp=0)
    o = np.exp(pd.concat([m.params, m.conf_int()], axis=1)).round(2); o.columns = ['OR', 'lo', 'hi']; o['p'] = m.pvalues.round(4); save(o, 'pubmed_indexing_logit.csv'); print('articles', len(z), 'indexed %', round(100 * z.pubmed.mean(), 1))
    if a.labels == 'rebuilt':
        e = collections.Counter(p for u in d.units for p in itertools.combinations(sorted(set(u.split(';')) - {''}), 2))
        save(pd.DataFrame([(i, j, n) for (i, j), n in e.most_common() if n >= 5], columns=['a', 'b', 'records']).set_index('a'), 'collaboration_edges.csv')
    print('tables written to', T)
