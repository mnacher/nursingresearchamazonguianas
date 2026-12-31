"""Step 4. Figures 1-5 from the coded records (run 00_get_geodata.py first for the map). Layout differs slightly from the manuscript versions.
--labels as in step 3 (the network needs rebuilt affiliations and is always drawn from step 2)."""
import argparse, itertools, collections, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Circle, Patch
from importlib import import_module
from config import FIG, GEO, PERIODS
from coding import DIMS, CHAL
from themes import ORDER
from style import apply_figure_style, panel_letter
S = import_module('03_statistics')
COL = dict(zip(ORDER, ['#CC79A7', '#D55E00', '#E69F00', '#56B4E9', '#8B5A2B', '#F0E442', '#0072B2', '#009E73', '#BBBBBB']))
PC = ['#c6d5e6', '#8fb1d3', '#4a86bd', '#0b4a82']
MIL = [(1986, 'Nursing practice law'), (1988, 'Unified Health System'), (1994, 'Family Health Programme'), (2001, 'Curriculum guidelines'), (2007, 'REUNI university expansion'), (2020, 'COVID-19'), (2022, 'Nursing minimum wage law')]

def fig1(d, out):
    f, (a, b) = plt.subplots(2, 1, figsize=(7, 7.4), height_ratios=[1.3, 1], gridspec_kw=dict(hspace=.62)); yrs = np.arange(1984, 2027); bot = np.zeros(len(yrs))
    for t in ORDER:
        v = d[d.main_theme == t].year.value_counts().reindex(yrs, fill_value=0).values; a.bar(yrs, v, bottom=bot, color=COL[t], width=.85, label=t); bot += v
    for i, (y, _) in enumerate(MIL, 1): a.axvline(y, color='.4', lw=.6, ls=':', zorder=0); a.text(y, bot.max() * 1.05, str(i), ha='center', fontsize=7)
    a.set_ylabel('Records per year'); a.legend(ncol=3, loc='upper left', bbox_to_anchor=(-.02, -.1), fontsize=7); panel_letter(a, 'a', dx=-.1)
    f.text(.12, .015, 'Milestones: ' + '; '.join(f'{i}, {n}, {y}' for i, (y, n) in enumerate(MIL[:4], 1)) + ';\n' + '; '.join(f'{i}, {n}, {y}' for i, (y, n) in enumerate(MIL[4:], 5)) + '. 2026 is incomplete.', fontsize=7)
    sh = 100 * pd.crosstab(d.period, d.main_theme, normalize='index').reindex(PERIODS)[ORDER]; left = np.zeros(4)
    for t in ORDER:
        b.barh(range(4), sh[t], left=left, color=COL[t], height=.72)
        for j, w in enumerate(sh[t]):
            if w >= 5: b.text(left[j] + w / 2, j, f'{w:.0f}', ha='center', va='center', fontsize=7, color='white' if t in ('Infectious diseases', 'Hospital care & patient safety', 'Nursing education & workforce') else '#222')
        left += sh[t].values
    b.set_yticks(range(4), [f'{p} (n = {(d.period == p).sum():,})' for p in PERIODS]); b.invert_yaxis(); b.set_xlim(0, 100); b.set_xlabel('Share of records in the period (%)'); panel_letter(b, 'b', dx=-.1)
    f.savefig(out / 'figure1_timeline_themes.png'); plt.close(f)

def fig2(d, out):
    import geopandas as gpd
    a1 = gpd.read_file(GEO / 'ne_10m_admin_1_states_provinces.geojson'); a0 = gpd.read_file(GEO / 'ne_50m_admin_0_countries.geojson')
    nm = {'Para': 'Pará', 'Amapa': 'Amapá', 'Rondonia': 'Rondônia', 'Maranhao': 'Maranhão'}; g = {k: a1[(a1.adm0_a3 == 'BRA') & (a1.name == nm.get(k, k))].geometry.union_all() for k in ['Amazonas', 'Para', 'Acre', 'Amapa', 'Rondonia', 'Roraima', 'Mato Grosso', 'Maranhao', 'Tocantins']}
    g['GF'] = a1[a1.name == 'Guyane française'].geometry.union_all(); full = {'GY': ('GUY', 'Guyana'), 'SR': ('SUR', 'Suriname'), 'PE': ('PER', 'Peru'), 'CO': ('COL', 'Colombia'), 'EC': ('ECU', 'Ecuador'), 'BO': ('BOL', 'Bolivia'), 'VE': ('VEN', 'Venezuela')}
    for k, (iso, _) in full.items(): g[k] = a0[a0.ADM0_A3 == iso].geometry.union_all()
    pos = {'Amazonas': (-64.5, -4.3), 'Para': (-52.5, -4), 'Maranhao': (-45.2, -5), 'Mato Grosso': (-55.5, -13), 'Tocantins': (-48.2, -10.6), 'Roraima': (-61.6, 2.4), 'Rondonia': (-62.8, -10.9), 'Acre': (-70.5, -9.2), 'Amapa': (-48, 3.6), 'GY': (-60.6, 10), 'SR': (-55.4, 10), 'GF': (-49.6, 10), 'PE': (-75.5, -9.5), 'CO': (-73, 3), 'VE': (-66, 7), 'EC': (-78.4, -1.4), 'BO': (-64.5, -16.5)}
    x = d.assign(t=d.territories_final.str.split(';')).explode('t').reset_index(drop=True); T = pd.crosstab(x.t, x.main_theme).reindex(index=list(g), columns=ORDER, fill_value=0); n = T.sum(axis=1)
    f, a = plt.subplots(figsize=(7.2, 6.4)); a0.plot(ax=a, color='#efeeea', edgecolor='white', lw=.5); gpd.GeoSeries(list(g.values()), crs=4326).plot(ax=a, color='#dde3ea', edgecolor='white', lw=.6)
    for k in n.sort_values(ascending=False).index:
        px, py = pos[k]; r = max(.4, 3 * np.sqrt(n[k] / n.max())); s = 90; c = g[k].representative_point(); lab = full[k][1] if k in full else 'French Guiana' if k == 'GF' else nm.get(k, k)
        if k in ('GY', 'SR', 'GF', 'Amapa'): a.plot([px, c.x], [py, c.y], color='.45', lw=.6, zorder=3)
        for t in ORDER:
            w = 360 * T.loc[k, t] / n[k]
            if w: a.add_patch(Wedge((px, py), r, s - w, s, fc=COL[t], ec='white', lw=.3, zorder=4)); s -= w
        up = k in ('GY', 'SR', 'GF', 'Amapa'); a.text(px, py + (r + .2 if up else -r - .2), f'{lab} {n[k]:,}', ha='center', va='bottom' if up else 'top', fontsize=7, zorder=6)
    a.set_xlim(-82, -41); a.set_ylim(-20, 13); a.set_aspect('equal'); a.axis('off'); f.legend(handles=[Patch(fc=COL[t], label=t) for t in ORDER], ncol=3, loc='lower center', bbox_to_anchor=(.5, .0), fontsize=7)
    f.savefig(out / 'figure2_map.png'); plt.close(f)

def bars(ax, T, xl):
    k = T['item'].tolist(); h = .2
    for j, p in enumerate(PERIODS): ax.barh(np.arange(len(k)) + (j - 1.5) * h, T[p], h, color=PC[j], label=p)
    mx = T[PERIODS].values.max()
    for i, r in enumerate(T.itertuples(index=False)): ax.text(mx * 1.05, i, f'{r[-3]:.2f} ({r[-2]:.2f}–{r[-1]:.2f})', va='center', fontsize=7)
    ax.text(mx * 1.05, -.75, 'OR per decade (95% CI)', fontsize=7); ax.set_yticks(range(len(k)), k); ax.invert_yaxis(); ax.set_xlabel(xl); ax.set_xlim(0, mx * 1.45)

def fig3(d, out):
    f, (a, b) = plt.subplots(1, 2, figsize=(9.6, 5), width_ratios=[1.5, 1], gridspec_kw=dict(wspace=.3)); bars(a, S.trend(d, DIMS), 'Records mentioning the dimension (%)'); a.legend(fontsize=7, loc='upper center', bbox_to_anchor=(.4, -.11), ncol=4); panel_letter(a, 'a', dx=-.5)
    ser = {'Nursing-school author (inclusion route)': d.route.ne('nursing topic').groupby(d.period).mean()}
    for k, l in [('first_reg', 'First author in the region'), ('first_school', 'First author in a nursing school'), ('last_school', 'Last author in a nursing school')]: q = d[d[k].notna()]; ser[l] = q[k].astype(bool).groupby(q.period).mean()
    for (l, s), c in zip(ser.items(), ['#0072B2', '#009E73', '#D55E00', '#CC79A7']): b.plot(range(4), 100 * s.reindex(PERIODS), 'o-', color=c, label=l, ms=4)
    b.set_xticks(range(4), PERIODS, rotation=20); b.set_ylim(0, 100); b.set_ylabel('Share of records (%)'); b.legend(fontsize=7, loc='upper left'); panel_letter(b, 'b'); f.savefig(out / 'figure3_dimensions.png'); plt.close(f)

def fig4(d, out):
    f, (a, b) = plt.subplots(1, 2, figsize=(9.6, 4.2), width_ratios=[1.5, 1], gridspec_kw=dict(wspace=.12)); bars(a, S.trend(d, CHAL), 'Records mentioning the challenge (%)'); a.legend(fontsize=7, loc='upper center', bbox_to_anchor=(.4, -.11), ncol=4); panel_letter(a, 'a', dx=-.55)
    g = d.assign(g=d.groups.str.split(';')).explode('g').reset_index(drop=True)
    for j, (n, c) in enumerate([('Brazilian Amazon', '#009E73'), ('Andean Amazon', '#E69F00'), ('Guianas', '#0072B2')]): q = g[g.g == n]; b.barh(np.arange(6) + (j - 1) * .26, 100 * q[CHAL].mean(), .26, color=c, label=f'{n} (n = {len(q):,})')
    b.set_yticks(range(6), [''] * 6); b.invert_yaxis(); b.set_xlabel('Records by territory studied (%)'); b.legend(fontsize=7, loc='upper center', bbox_to_anchor=(.5, -.13), ncol=2); panel_letter(b, 'b', dx=-.05); f.savefig(out / 'figure4_challenges.png'); plt.close(f)

def fig5(d, full, out):
    import networkx as nx
    f, (a, b) = plt.subplots(1, 2, figsize=(9.6, 5), width_ratios=[1, 1.35]); o = ['Regional only', 'Several regional units', 'Regional + rest of country', 'International', 'No regional author']; s = 100 * pd.crosstab(d.period, d.collaboration, normalize='index').reindex(PERIODS)[o]; bot = np.zeros(4)
    for k, c in zip(o, ['#0072B2', '#56B4E9', '#009E73', '#E69F00', '#BBBBBB']): a.bar(range(4), s[k], bottom=bot, color=c, label=k, width=.7); bot += s[k].values
    a.set_xticks(range(4), PERIODS, rotation=20); a.set_ylabel('Records with a mapped affiliation (%)'); a.legend(fontsize=7, loc='upper center', bbox_to_anchor=(.5, -.14), ncol=2); panel_letter(a, 'a')
    U = full.units.map(lambda u: sorted(set(u.split(';')) - {'', 'Other'})); N = collections.Counter(x for u in U for x in u); G = nx.Graph(); [G.add_edge(*p, w=n) for p, n in collections.Counter(p for u in U for p in itertools.combinations(u, 2)).items() if n >= 5]
    P = nx.circular_layout(sorted(G)); P['BR-other'] = np.zeros(2) if 'BR-other' in P else None; m = max(w for *_, w in G.edges(data='w'))
    for i, j, w in G.edges(data='w'): b.plot(*zip(P[i], P[j]), color='.6', lw=.4 + 6 * w / m, alpha=.6, zorder=1)
    reg = {'AM', 'PA', 'AP', 'RR', 'RO', 'AC', 'MT', 'MA', 'TO', 'GF', 'SR', 'GY', 'AND'}
    for k in G: b.scatter(*P[k], s=60 + 900 * N[k] / max(N.values()), color='#0072B2' if k in reg else '#E69F00', zorder=2, ec='white'); b.text(P[k][0] * 1.13, P[k][1] * 1.13 + (0 if k != 'BR-other' else -.17), {'BR-other': 'Rest of Brazil', 'Andean-other': 'Andean (non-Amazon)', 'AND': 'Andean Amazon'}.get(k, k), ha='center', va='center', fontsize=7.5, zorder=3)
    b.set_xlim(-1.35, 1.35); b.set_ylim(-1.3, 1.3); b.axis('off'); panel_letter(b, 'b', dx=0); f.savefig(out / 'figure5_collaboration.png'); plt.close(f)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--labels', choices=['draft', 'rebuilt'], default='rebuilt'); a = ap.parse_args(); apply_figure_style()
    d = S.load(a.labels); out = FIG / a.labels; out.mkdir(exist_ok=True); fig1(d, out); fig2(d, out); fig3(d, out); fig4(d, out); fig5(d, S.load('rebuilt'), out); print('figures written to', out)
