"""Map 2018 Census occupation codes (ATUS 2020 and later) to 2010 Census codes and to occ1990dd.
Sources: Census Bureau 2018 occupation code list and crosswalk, and the Autor (2015) occ2010 to occ1990dd crosswalk from ddorn.net (both in inputs/).
Output: out/occ18_map.csv (c18, c10, occ1990dd, how)."""
import pandas as pd, sys, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XW = os.path.join(W, 'inputs', '2018-occupation-code-list-and-crosswalk.xlsx')
WEBB = os.environ.get('WEBB_DTA', 'inputs/onet_to_occ1990dd.dta')  # Webb's crosswalk, see inputs/SOURCES.tsv

DORN = os.path.join(W, 'inputs', 'dorn', 'occ2010_occ1990dd.dta')  # Autor (2015) crosswalk from ddorn.net, as the paper says
dorn = pd.read_stata(DORN)
c10_dd = dorn.assign(occ=dorn.occ.astype(int)).dropna().set_index('occ').occ1990dd.astype(int)

# 1. one-to-one rows of the main crosswalk sheet
m = pd.read_excel(XW, sheet_name='2010 to 2018 Crosswalk ', header=None, skiprows=4, dtype=str)
m.columns = ['soc10', 'c10', 't10', 'soc18', 'c18', 't18']
for c in ['c10', 'c18']:
    m[c] = pd.to_numeric(m[c].str.strip(), errors='coerce')
pairs = m.dropna(subset=['c10', 'c18'])[['c18', 'c10']].astype(int).assign(how='crosswalk row')
# 2. the code-change sheet: a 2010 code followed by the 2018 codes it became (2010 code forward-filled)
ch = pd.read_excel(XW, sheet_name='Occ Code Changes', header=None, skiprows=3, dtype=str).iloc[:, :3]
ch.columns = ['c10', 't10', 'c18']
for c in ['c10', 'c18']:
    ch[c] = pd.to_numeric(ch[c].astype(str).str.strip(), errors='coerce')
ch['c10'] = ch['c10'].ffill()
chp = ch.dropna(subset=['c18'])[['c18', 'c10']].astype(int).assign(how='code-change sheet')
allp = pd.concat([chp, pairs])  # code-change sheet first: it names the source of split and new codes
# one 2010 code per 2018 code: the first listed; record how many candidates
cand = allp.groupby('c18').c10.apply(lambda s: sorted(set(s)))
first = allp.drop_duplicates('c18')
out = first.set_index('c18')
out['n_c10_candidates'] = cand.str.len()
out['c10_candidates'] = cand.apply(lambda l: ' '.join(map(str, l)))
out['occ1990dd'] = out.c10.map(c10_dd)
# a 2010 code with no occ1990dd in Webb: try the other candidates
for c18, r in out[out.occ1990dd.isna()].iterrows():
    for c in cand[c18]:
        if c in c10_dd.index:
            out.loc[c18, 'occ1990dd'] = c10_dd[c]; out.loc[c18, 'how'] += ' (other candidate)'; break
# fallback: Webb's crosswalk (2010 Census code to occ1990dd) for codes the Dorn file lacks
webb = pd.read_stata(WEBB)
w_dd = webb.groupby('occ').occ1990dd.agg(lambda s: s.mode().iloc[0]).astype(int)
for c18, r in out[out.occ1990dd.isna()].iterrows():
    for c in cand[c18]:
        if c in w_dd.index:
            out.loc[c18, 'occ1990dd'] = w_dd[c]; out.loc[c18, 'how'] += ' (occ1990dd from Webb)'; break
out = out.reset_index()
out.to_csv(os.path.join(W, 'out', 'occ18_map.csv'), index=False)
print('2018 codes mapped:', len(out), ' with occ1990dd:', out.occ1990dd.notna().sum(), ' several 2010 candidates:', (out.n_c10_candidates > 1).sum())
print('no occ1990dd:', out[out.occ1990dd.isna()][['c18', 'c10']].values.tolist())
