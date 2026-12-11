# Row 123: AI and the Extended Workday (Jiang, Park, Xiao and Zhang), improvement of 2026-12-10

Code written from the paper that rebuilds the ChatGPT difference-in-differences on weekly work hours (Table 2,
Panel A, column 1 of the version dated December 17, 2025: 0.075, 8,148 observations) from the public American Time
Use Survey microdata and the published Eisfeldt, Schubert, Taska and Zhang occupation exposure file. The authors
published no code and no data. Result: the chain runs from raw public data and does not match (0.0577 against 0.075).
See out/checks.txt.

## Inputs and how to get them

- ATUS 2003-2023 multi-year files (BLS, https://www.bls.gov/tus/data/datafiles-0323.htm): atusresp-0323.zip,
  atussum-0323.zip, atuscps-0323.zip, the interview and ATUS-CPS data dictionaries, the 2003-2023 coding lexicon.
  bls.gov refuses scripts: download in a browser. Alternative: an IPUMS ATUS extract (sign-in). Here they were
  downloaded by the project lead and filed on the external disk (see inputs/SOURCES.tsv); unzip the three zips into
  one folder (here the row's improve/atus/ on the disk).
- inputs/genaiexp_estz_occscores.csv: the Eisfeldt et al. occupation exposure (SOC 2010), from
  github.com/gschubert/website (linked from https://sites.google.com/view/gregorschubert/data). Public.
- inputs/2018-occupation-code-list-and-crosswalk.xlsx: Census Bureau, 2018 occupation code list and 2010 to 2018
  crosswalk. Public, fetched by script.
- inputs/dorn/occ2010_occ1990dd.dta: Autor (2015) crosswalk from https://www.ddorn.net/data.htm. Public.
- Webb's crosswalk onet_to_occ1990dd.dta (O*NET-SOC 2010 to 2010 Census code to occ1990dd): filed on the disk for
  census row 72 (path in the scripts and SOURCES.tsv). Public from Webb's site, as far as I know (not checked).
- gate/: copies of the later version, the conference copy and the pages read when searching for a package.

## Scripts (run in this order, Python 3 with pandas, numpy, statsmodels)

1. code/01_occ_map.py: 2018 Census occupation codes to 2010 codes (Census Bureau crosswalk: the code-change sheet
   first, then the one-to-one rows; the first 2010 code of a split or merge) and to occ1990dd (Autor 2015, Webb as a
   fallback). Writes out/occ18_map.csv.
2. code/02_atus_extract.py [ATUS folder]: one row per respondent with the variables the chain needs, the work minutes
   (activity codes 050101, 050202, 050203, 050204, 050289) and the leisure minutes. Writes atus_resp.pkl (57 MB) to
   the path in ATUS_PKL (default: the row's improve/ folder on the disk).
3. code/03_exposure.py --route steps|webb|census: exposure by occ1990dd. steps (the reported run) follows the printed
   three steps (SOC to 2010 Census code by Webb, Census code to occ1990dd by Autor 2015, equal weights at each step).
   Writes out/exposure_occ1990dd_<route>.csv. Run it once per route you need.
4. code/04_table2.py: sample rules, gates G1 to G3, equation (3) with fixed effects as dummies, ATUS weights,
   standard errors clustered by occupation and state. Appends one line per run to out/table2_ours.csv (the line
   tagged "reported" is the reported run; lines with an empty tag are a first pass on --route webb; "diagnostic"
   lines are one switch at a time). Switches: --rankset all|sample, --rankw no|yes, --winsor no|yes,
   --work main|alt, --dep work|leis, --route steps|webb|census, --tech list|range, --tag <text>.

Run: python3 code/01_occ_map.py; python3 code/02_atus_extract.py <ATUS folder>; python3 code/03_exposure.py --route
steps; python3 code/04_table2.py --tag reported. About ten seconds each.

## Outputs

out/checks.txt (every pair of numbers and the verdict), out/choices.tsv (every choice the paper does not settle),
out/table2_ours.csv, out/occ18_map.csv, out/exposure_occ1990dd_*.csv.
