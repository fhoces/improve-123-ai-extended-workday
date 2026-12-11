"""Equation (3): weekly work hours on generative AI exposure (percentile rank) x POST, ATUS 2022 and 2023.
Sample rules of the December 2025 version (page 9). Prints G1, G2, G3, the coefficient, and writes out/table2_ours.csv.
Switches (defaults are the run reported as the match):
  --rankset all|sample     percentile rank over every occ1990dd with exposure, or only those in the regression sample
  --rankw no|yes           rank unweighted, or weighted by the ATUS weights of the sample
  --winsor no|yes          winsorize weekly hours at the 1st and 99th percentiles (of the regression sample)
  --work main|alt          the six work labels, or with 050103 and 050189 added
  --dep work|leis          dependent variable
  --route steps|webb|census exposure file from 03_exposure.py (steps = footnote 17, the reported run)
  --tech list|range        tech exclusion codes 6470-6780, 7380, 7460, 7490 (December) or 7380-7460 (NBER)
"""
import pandas as pd, numpy as np, os, argparse, statsmodels.api as sm
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKL = os.environ.get('ATUS_PKL', 'work/atus_resp.pkl')  # 57 MB, rebuilt by 02_atus_extract.py
ap = argparse.ArgumentParser()
for k, v in [('rankset', 'all'), ('rankw', 'no'), ('winsor', 'no'), ('work', 'main'), ('dep', 'work'), ('route', 'steps'), ('tech', 'list'), ('tag', '')]:
    ap.add_argument('--' + k, default=v)
a = ap.parse_args()

d = pd.read_pickle(PKL)
d = d[(d.TUYEAR >= 2004) & (d.TUYEAR <= 2023)].copy()
emp = d.TELFS.isin([1, 2])
d['occ'] = np.where(d.TEIO1OCD > 0, d.TEIO1OCD, d.PEIO1OCD)
d['ind'] = np.where(d.TEIO1ICD > 0, d.TEIO1ICD, d.PEIO1ICD)
d['ind51'] = np.where(d.TRDTIND1 > 0, d.TRDTIND1, d.PRDTIND1)
age = d.TEAGE.between(16, 65)
stud = (d.TESCHFT == 1) & (d.TEAGE < 25)
mil = (d.ind == 9590) | d.ind.between(9600, 9900)
if a.tech == 'list':
    tech = d.ind.between(6470, 6780) | d.ind.isin([7380, 7460, 7490])
else:
    tech = d.ind.between(6470, 6780) | d.ind.between(7380, 7460) | (d.ind == 7490)
base = age & ~stud & ~mil & (d.occ > 0) & d.TELFS.isin([1, 2, 3, 4])
print(f'G1: {base.sum():,} respondents 2004-2023 (paper 131,324); after tech exclusion {(base & ~tech).sum():,} (paper 124,385)')
d = d[base & ~tech].copy()

# weekly hours
wk = 'work_min' if a.work == 'main' else 'work_min_alt'
d['work'] = (d[wk] / 60 * 7).clip(upper=168)
d['leis'] = (d['leis_min'] / 60 * 7).clip(upper=168)
w_all = d.TUFNWGTP.where(d.TUFNWGTP > 0, d.TU20FWGT)
def wstats(x, w):
    m = np.average(x, weights=w); return m, np.sqrt(np.average((x - m) ** 2, weights=w))
mw, sw = wstats(d.work, w_all); ml, sl = wstats(d.leis, w_all)
print(f'G2: work mean {mw:.1f} SD {sw:.1f} (paper 35.2, 30.4); leisure mean {ml:.1f} SD {sl:.1f} (paper 55.3, 27.2); unweighted work mean {d.work.mean():.1f}')

# 2022 and 2023
s = d[d.TUYEAR.isin([2022, 2023])].copy()
om = pd.read_csv(os.path.join(W, 'out', 'occ18_map.csv'))
s['occ1990dd'] = s.occ.map(om.set_index('c18').occ1990dd)
ex = pd.read_csv(os.path.join(W, 'out', f'exposure_occ1990dd_{a.route}.csv'))
s = s.merge(ex[['occ1990dd', 'genai']], on='occ1990dd', how='left')
s['w'] = s.TUFNWGTP
n0 = len(s)
print(f'2022-2023 after sample rules: {n0:,}; no occ1990dd: {s.occ1990dd.isna().sum()} (weight share {s.w[s.occ1990dd.isna()].sum()/s.w.sum():.3%}); '
      f'no exposure: {s.genai.isna().sum()} (weight share {s.w[s.genai.isna()].sum()/s.w.sum():.3%})')
s = s.dropna(subset=['genai'])
# percentile rank 1 to 100 across occupations
if a.rankset == 'all':
    r = ex[['occ1990dd', 'genai']].copy(); r['wt'] = 1.0
else:
    r = s.groupby('occ1990dd').agg(genai=('genai', 'first'), wt=('w', 'sum')).reset_index()
if a.rankw == 'no':
    r['pct'] = r.genai.rank(pct=True, method='average')
else:
    r = r.sort_values('genai'); cw = r.wt.cumsum(); r['pct'] = (cw - r.wt / 2) / r.wt.sum()
r['rank'] = np.ceil(r.pct * 100).clip(1, 100)
s['rank'] = s.occ1990dd.map(r.set_index('occ1990dd')['rank'])

y = a.dep
if a.winsor == 'yes':
    lo, hi = s[y].quantile([0.01, 0.99]); s[y] = s[y].clip(lo, hi)
need = ['TEAGE', 'TRCHILDNUM', 'TESEX', 'PEEDUCA', 'PEMARITL', 'PTDTRACE', 'GESTFIPS', 'ind51', 'TUMONTH', 'TUDIARYDAY', 'w']
s = s[(s[['TESEX', 'PEEDUCA', 'PEMARITL', 'PTDTRACE', 'GESTFIPS', 'ind51']] > 0).all(axis=1) & (s.w > 0)].copy()
s['post'] = (s.TUYEAR == 2023).astype(float)
s['x'] = s['rank'] * s['post']
fe = pd.DataFrame({
    'sex': s.TESEX, 'edu': s.PEEDUCA, 'mar': s.PEMARITL, 'race': s.PTDTRACE,
    'occ': s.occ1990dd.astype(int), 'stateyr': s.GESTFIPS.astype(str) + '_' + s.TUYEAR.astype(str),
    'indyr': s.ind51.astype(int).astype(str) + '_' + s.TUYEAR.astype(str),
    'ym': s.TUYEAR.astype(str) + '_' + s.TUMONTH.astype(str), 'dow': s.TUDIARYDAY}).astype(str)
X = pd.concat([s[['x', 'TEAGE', 'TRCHILDNUM']].reset_index(drop=True),
               pd.get_dummies(fe.reset_index(drop=True), drop_first=True, dtype=float)], axis=1)
X = sm.add_constant(X)
groups = np.column_stack([pd.factorize(s.occ1990dd)[0], pd.factorize(s.GESTFIPS)[0]])
res = sm.WLS(s[y].values, X.values.astype(float), weights=s.w.values).fit(cov_type='cluster', cov_kwds={'groups': groups})
b, se = res.params[1], res.bse[1]
print(f'G3: observations {len(s):,} (paper 8,148)')
print(f'RESULT dep={y} switches={vars(a)}: coefficient {b:.4f} (t {b/se:.2f}); x50 = {b*50:.2f} hours; paper {"0.075" if y=="work" else "-0.077"}')
out = os.path.join(W, 'out', 'table2_ours.csv')
row = pd.DataFrame([dict(vars(a), coef=b, se=se, t=b / se, n=len(s), g1=int(base.sum()), g1_tech=len(d))])
row.to_csv(out, mode='a', header=not os.path.exists(out), index=False)
