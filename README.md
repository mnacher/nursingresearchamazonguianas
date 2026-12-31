# Nursing research in the Amazon and the Guianas

Code for the bibliometric review *The emergence of nursing research in the Amazon and the Guianas: scientific development, territorial inequalities and unmet research needs* (Nacher, Lecante, Mazel, Balu, Goumont, Labourg, Eutrope, Fremery; manuscript in preparation).

OpenAlex, PubMed, LILACS/BDENF and SciELO were searched on 1–2 December 2026, with no date or language limits. Records were merged, deduplicated, screened with explicit rules, and coded by theme, territory, nursing dimension, Amazon-specific challenge and author affiliation.

## This code is partly a reconstruction

The original scripts for merging, coding, statistics and figures were not found. On 31 December 2026 they were rebuilt with Claude (Anthropic) from the Methods, Table S3, the saved exports and the shared rules of the author's related reviews, then compared record by record with the draft's coded dataset (Supplementary Data S1).

| Part | Status |
|---|---|
| `00_openalex_search.ps1` | Original |
| `rules.py`, `common.py` | Original rules shared with the related reviews |
| `01_merge_screen.py` | Rebuilt around the original rules |
| `coding.py`, `themes.py`, `affiliations.py`, `02`–`05` | Reconstructed; term lists were adjusted against the draft's codes |

## Agreement with the draft

| Check | Result |
|---|---|
| Records retained | 9,515 by the rebuilt code, 9,545 in the draft; all 9,515 are in the draft |
| The 30 others | Duplicates (same DOI, or same title and year) that the draft kept |
| Territories studied | 100% agreement |
| Ten dimensions, six challenges | 99.6–100% agreement, kappa 0.96–1.00 |
| Main theme | 92% agreement, kappa 0.91 (91% on the 30% of records held out while tuning) |
| Nephrology subset | 124 records, against 116 |
| First author based in the region / in a nursing school | 98.6% / 99.2%, where known in both |
| Collaboration type | 92% agreement, kappa 0.89 |

Because the term lists were adjusted against the draft's codes, this shows that the draft can be reproduced. It does not show that the codes are correct, which needs manual validation. Full results: `results/tables/check_screening.csv` and `check_coding.csv`.

`results/tables/draft/` and `results/figures/draft/` use the draft's codes (except the co-authorship network, which always uses the reconstructed affiliations); `rebuilt/` uses the reconstructed ones. Figure layout differs from the manuscript.

## Inputs (not in this repository)

The raw exports contain abstracts and authors' email addresses, so they are not redistributed. Place them as follows:

| File | Content |
|---|---|
| `data/raw/nursing_openalex_part1.jsonl` | OpenAlex, 11,488 records |
| `data/raw/nursing_openalex_part2_recovered.jsonl` | 215 further OpenAlex records recovered from the coded data |
| `data/raw/nursing_pubmed.txt` | PubMed, MEDLINE format, 1,433 records |
| `data/raw/nursing_lilacs_bdenf.ris` | LILACS/BDENF, 1,283 records |
| `data/raw/nursing_scielo.ris` | SciELO, 1,036 records |
| `data/published/Supplementary_Data_S1_nursing_records.xlsx` | The draft's coded records |

The second part of the OpenAlex download (226 of 11,714 records) was not found. The 215 retained records were recovered without abstracts or affiliations, so their inclusion and territories are carried over from the draft instead of being recomputed. The other 11 were excluded in the draft.

## Running it

Python 3.10 or later, from `code/`:

```
pip install -r ../requirements.txt
python 00_get_geodata.py
python 01_merge_screen.py
python 02_code_records.py            # --corpus rebuilt for the 9,515 records
python 03_statistics.py              # --labels draft for the draft's codes
python 04_figures.py
python 05_check_against_draft.py     # after step 2 with the default corpus
```

Steps 2 (default corpus), 5 and the `--labels draft` option need the Supplementary Data S1 file.

## Known limitations of the rules

- OpenAlex's "Nursing" field also covers nutrition and dietetics. Records classified in it are retained without needing a nursing term or a nursing-school author.
- Dimension and challenge terms match parts of words, as in the draft: `climat` also matches *climatério*, and `border` also matches *borderline*.
- Affiliations are mapped by place and institution names, so homonyms can be misassigned.
- Searches run today will not return the December 2026 records exactly.
