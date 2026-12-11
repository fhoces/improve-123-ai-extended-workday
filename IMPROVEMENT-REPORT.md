# Improvement report: AI and the Extended Workday

| | |
|---|---|
| Study | AI and the Extended Workday: Productivity, Contracting Efficiency, and Distribution of Rents |
| Authors | Wei Jiang, Junyoung Park, Rachel J. Xiao and Shen Zhang, 2025 |
| Version used | Draft of 17 December 2025 (AEA 2026 program); the census scored NBER Working Paper 33536 |
| Census score before | 3 of 7: method described in detail, no code published |
| Census score after | 5 of 7: the whole chain runs from public raw data and does not match; marks "our code", "public raw data", "the authors' own public exposure file", "crosswalks chosen by us" |
| Date | 10 December 2026 |
| Done by | Claude Opus 5.5 (search, plan, code and checks), under the census project's improvement protocol |
| Cost | 7.89 dollars at list prices (search, plan, code and checks) |

## 1. Summary
The paper asks whether workers in occupations more exposed to AI work longer days. Its main output (Table 2, panel A,
column 1 of the later draft) is a difference-in-differences on the American Time Use Survey around the release of
ChatGPT: 0.075 more weekly hours per percentile of exposure, 3.75 hours per interquartile step. The authors published no
code; their inputs are public. This repository runs the whole chain from the raw survey files. It gives 0.058 (t 1.97),
2.88 hours per interquartile step: same sign, about a quarter smaller. The study moves from 3 to 5 of 7.

## 2. What the authors published
The paper only; the inputs are public. The later draft changed the exposure measure and the main number. See
`original/README.md`. The census project lead chose to target the later draft, with a match when our coefficient
rounds to 0.075 at three decimals.

## 3. What was improved
Four scripts: respondents' occupation codes mapped to the 1990 occupation scheme, the extract of respondents and their
weekly work and leisure hours, exposure by occupation following the three steps the paper prints, and the
difference-in-differences of Table 2.

## 4. How it was checked

| Check | Ours | Paper |
|---|---|---|
| Respondents 2004 to 2023 | 130,009 | 131,324 |
| After the exclusion of tech occupations | 123,010 | 124,385 |
| Weekly work hours, mean and SD | 35.0 and 30.4 | 35.2 and 30.4 |
| Weekly leisure hours, mean and SD | 51.6 and 25.9 | 55.3 and 27.2 |
| Observations in the main regression | 8,027 | 8,148 |
| **Main coefficient** | **0.0577** | **0.075** |

The counts are within about 1.5 percent; leisure, which the paper defines only by examples, is off. The main coefficient
does not match. One choice at a time (rank over the sample, weighted rank, winsorized hours, more work codes, other tech
codes) gives 0.050 to 0.057: none reaches 0.075, and nothing was tuned toward it. The census project ran the chain again
from this repository's copy and got the same numbers.

## 5. What it does not do
It does not match the main output. The likely cause is the step from respondents' 2018 occupation codes to the 1990
scheme: the paper does not say how it was done and mentions manual coding, and the authors cite IPUMS ATUS, whose
harmonized occupation variable needs a sign-in and was not used. The runner-up (Table 3) was not built.

## 6. Choices the paper does not state
All 19 in `improved/out/choices.tsv`. The main ones: the 2018 to 2010 occupation crosswalk (the first 2010 code of a
split); equal weights at each step of the exposure mapping; the employed respondents kept; the percentile rank over all
occupations with exposure, unweighted.

## 7. How to get the data
All public; see the README and `improved/inputs/SOURCES.tsv`. The repository holds no data.

## 8. How to run it
Python 3; four commands, in the README.

## 9. Files
`original/README.md`: what the authors published. `improved/code/`: the scripts. `improved/out/`: our outputs, the
checks and the choices. `improved/inputs/SOURCES.tsv`: every input with its address and hash.
