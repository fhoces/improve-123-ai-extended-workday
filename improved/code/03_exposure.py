"""Generative AI exposure by occ1990dd from the Eisfeldt et al. occupation file (SOC 2010, 6 digits).
Switch --route steps (the paper's three steps: Webb SOC to Census code, Autor (2015) Census code to occ1990dd; the reported run)
             or webb (Webb's own occ1990dd column)
             or census (Census Bureau SOC 2010 to 2010 Census code, then the Autor (2015) crosswalk).
Equal weights at each step (TXT line 568). Output: out/exposure_occ1990dd_<route>.csv"""
import pandas as pd, numpy as np, os, argparse
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEBB = os.environ.get('WEBB_DTA', 'inputs/onet_to_occ1990dd.dta')  # Webb's crosswalk, see inputs/SOURCES.tsv
ap = argparse.ArgumentParser(); ap.add_argument('--route', default='webb'); a = ap.parse_args()
e = pd.read_csv(os.path.join(W, 'inputs', 'genaiexp_estz_occscores.csv'))
if a.route == 'steps':
    # footnote 17 (Dec. footnote 19): SOC 2010 to 2010 Census code by Webb, then 2010 Census code to occ1990dd by Autor (2015)
    w = pd.read_stata(WEBB); w['soc6'] = w.onetsoccode.str[:7]
    dorn = pd.read_stata(os.path.join(W, 'inputs', 'dorn', 'occ2010_occ1990dd.dta')); dorn['occ'] = dorn.occ.astype(int)
    sc = w[['soc6', 'occ']].drop_duplicates()
    x0 = e.merge(sc, left_on='soc2010', right_on='soc6', how='inner')
    c = x0.groupby('occ').genaiexp_estz_total.mean().reset_index()          # equal weights: SOC codes within a Census code
    c = c.merge(dorn, on='occ', how='inner')
    dd = c.groupby('occ1990dd').agg(genai=('genaiexp_estz_total', 'mean'), n_soc=('occ', 'nunique')).reset_index()  # equal weights: Census codes within occ1990dd
    dd['occ1990dd'] = dd.occ1990dd.astype(int)
    dd.to_csv(os.path.join(W, 'out', 'exposure_occ1990dd_steps.csv'), index=False)
    print('route steps: SOC codes matched', x0.soc2010.nunique(), 'of', len(e), '; occ1990dd with exposure:', len(dd)); raise SystemExit
if a.route == 'webb':
    w = pd.read_stata(WEBB)
    w['soc6'] = w.onetsoccode.str[:7]
    pairs = w[['soc6', 'occ1990dd']].drop_duplicates()
else:
    m = pd.read_excel(os.path.join(W, 'inputs', '2018-occupation-code-list-and-crosswalk.xlsx'), sheet_name='2010 to 2018 Crosswalk ', header=None, skiprows=4, dtype=str)
    m.columns = ['soc10', 'c10', 't10', 'soc18', 'c18', 't18']
    m = m.dropna(subset=['soc10', 'c10']); m['soc6'] = m.soc10.str.strip(); m['c10'] = pd.to_numeric(m.c10.str.strip(), errors='coerce')
    dorn = pd.read_stata(os.path.join(W, 'inputs', 'dorn', 'occ2010_occ1990dd.dta')); dorn['occ'] = dorn.occ.astype(int)
    m = m.merge(dorn, left_on='c10', right_on='occ', how='inner')
    pairs = m[['soc6', 'occ1990dd']].drop_duplicates()
x = e.merge(pairs, left_on='soc2010', right_on='soc6', how='inner')
print('route', a.route, ': SOC codes matched', x.soc2010.nunique(), 'of', len(e))
dd = x.groupby('occ1990dd').agg(genai=('genaiexp_estz_total', 'mean'), n_soc=('soc2010', 'nunique')).reset_index()
dd['occ1990dd'] = dd.occ1990dd.astype(int)
dd.to_csv(os.path.join(W, 'out', f'exposure_occ1990dd_{a.route}.csv'), index=False)
print('occ1990dd with exposure:', len(dd))
