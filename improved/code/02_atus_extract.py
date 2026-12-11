"""Read the ATUS 2003-2023 multi-year files and write one row per respondent with the variables the chain needs.
Input: ATUS folder (argument 1, the unzipped atusresp_0323.dat, atussum_0323.dat, atuscps_0323.dat).
Output: out/atus_resp.parquet (or .pkl)."""
import pandas as pd, os, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKL = os.environ.get('ATUS_PKL', 'work/atus_resp.pkl')  # 57 MB, rebuilt by 02_atus_extract.py
A = sys.argv[1] if len(sys.argv) > 1 else 'inputs/atus'
resp = pd.read_csv(os.path.join(A, 'atusresp_0323.dat'), usecols=['TUCASEID', 'TULINENO', 'TUYEAR', 'TUMONTH', 'TUDIARYDAY',
        'TEIO1OCD', 'TEIO1ICD', 'TRDTIND1', 'TELFS', 'TESCHFT', 'TESCHENR', 'TUFNWGTP', 'TU20FWGT', 'TRCHILDNUM'])
summ_cols = pd.read_csv(os.path.join(A, 'atussum_0323.dat'), nrows=0).columns
act = [c for c in summ_cols if c[0] == 't' and c[1:].isdigit()]
summ = pd.read_csv(os.path.join(A, 'atussum_0323.dat'), usecols=['TUCASEID', 'TEAGE', 'TESEX', 'PEEDUCA', 'PTDTRACE', 'PEHSPNON'] + act)
cps = pd.read_csv(os.path.join(A, 'atuscps_0323.dat'), usecols=['TUCASEID', 'TULINENO', 'GESTFIPS', 'PEIO1OCD', 'PEIO1ICD', 'PRDTIND1', 'PEMARITL', 'PEMLR'])
d = resp.merge(summ, on='TUCASEID', how='left', validate='1:1')
d = d.merge(cps, on=['TUCASEID', 'TULINENO'], how='left', validate='1:1')
print('respondents', len(d), 'with CPS line', d.GESTFIPS.notna().sum())
# work minutes: the six labels of the paper (TXT lines 316 to 323) in the 2003-2023 lexicon.
# 050205 (waiting associated with work-related activities) is folded into 050289 in the multi-year lexicon.
WORK = ['t050101', 't050202', 't050203', 't050204', 't050289']
d['work_min'] = d[WORK].sum(axis=1)
d['work_min_alt'] = d['work_min'] + d['t050103'] + d['t050189']   # switch: add security procedures related to work and working n.e.c.
# leisure minutes (neighbour check only): socializing, relaxing and leisure (12), sports, exercise and recreation (13),
# plus personal care and eating above seven hours a day (01 except 0103 health-related self care, and 11)
c01 = [c for c in act if c.startswith('t01') and not c.startswith('t0103')]
c11 = [c for c in act if c.startswith('t11')]
c12 = [c for c in act if c.startswith('t12')]
c13 = [c for c in act if c.startswith('t13')]
d['esp_min'] = d[c01 + c11].sum(axis=1)
d['leis_min'] = d[c12 + c13].sum(axis=1) + (d['esp_min'] - 420).clip(lower=0)
d = d.drop(columns=act)
d.to_pickle(PKL)
print(d.TUYEAR.value_counts().sort_index().to_dict())
