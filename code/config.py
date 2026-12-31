"""Paths used by every step."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
RAW, GEO, PUB = (ROOT / 'data' / x for x in ('raw', 'geo', 'published'))
TAB, FIG, WORK = ROOT / 'results' / 'tables', ROOT / 'results' / 'figures', ROOT / 'work'
for p in (RAW, GEO, PUB, TAB, FIG, WORK): p.mkdir(parents=True, exist_ok=True)
S1 = PUB / 'Supplementary_Data_S1_nursing_records.xlsx'
PERIODS = ['<2010', '2010–2014', '2015–2019', '2020–2026']
STATES = {'BR:Amazonas': 'Amazonas', 'BR:Para': 'Para', 'BR:Acre': 'Acre', 'BR:Amapa': 'Amapa', 'BR:Rondonia': 'Rondonia', 'BR:Roraima': 'Roraima',
          'BR:Mato Grosso': 'Mato Grosso', 'BR:Maranhao': 'Maranhao', 'BR:Tocantins': 'Tocantins'}
def period(y):
    return PERIODS[0] if y < 2010 else PERIODS[1] if y < 2015 else PERIODS[2] if y < 2020 else PERIODS[3]
