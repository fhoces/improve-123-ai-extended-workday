# Improvement of "AI and the Extended Workday" (Jiang, Park, Xiao and Zhang)

NBER Working Paper 33536; later draft of 17 December 2025.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 10 December 2026. It holds code and no data.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published no code; their inputs are public | (nothing of the authors' to copy) |
| `improved/` | Python code for the chain from the raw American Time Use Survey files and the public exposure file to Table 2 panel A column 1 of the later draft; the list of choices; the checks; our outputs | the census project |

## How to get the data

All inputs are public. Their addresses, fetch dates and sha256 are in `improved/inputs/SOURCES.tsv`:

- the ATUS 2003 to 2023 multi-year files (respondent, activity, activity summary, ATUS-CPS), from the BLS data page
  (bls.gov refuses scripts: download them in a browser);
- the Eisfeldt and others exposure file by occupation (`genaiexp_estz_occscores.csv`), from GitHub;
- the Census Bureau 2018 occupation code list and crosswalk, and David Dorn's occ2010 to occ1990dd crosswalk;
- Webb's O*NET to occ1990dd crosswalk (`onet_to_occ1990dd.dta`), from Michael Webb's page.

## Running

Python 3 with pandas, numpy, statsmodels and pyreadstat. Put the inputs in `improved/inputs/` (the ATUS files unzipped
in `improved/inputs/atus/`), or set `WEBB_DTA` and `ATUS_PKL` and pass the ATUS folder to script 02. From `improved/`:

    python3 code/01_occ_map.py
    python3 code/02_atus_extract.py inputs/atus
    python3 code/03_exposure.py --route steps
    python3 code/04_table2.py --tag reported

Each takes about ten seconds. The census project ran the chain again from this repository's copy: the same
coefficient to every digit, and the same intermediate files byte for byte.
