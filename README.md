# Visits abroad by defence ministers and military chiefs, 2000 to 2026

**Cantay Caliskan · University of Rochester · Dataset version 8**

[Visit table](data/visits.csv) · [Codebook](CODEBOOK.md) · [Collection and revisions](docs/methods.md) · [Sources](SOURCES.md) · [Citation](CITATION.cff)

The dataset records **22,041 visits** by officials representing 176 countries, NATO and the European Union. It covers 195 destinations from 1 January 2000 through 22 December 2026. Defence ministers account for 10,262 visits and military officers for 11,779. These are the observations used in manuscript version 12 of *A global dataset of visits abroad by defence ministers and military chiefs, 2000–2026*.

One row represents one official visiting one foreign destination on one occasion. A minister who visits three countries on a tour contributes three rows. A minister and a military chief at the same meeting can each contribute a row. For a multilateral meeting, the host identifies the venue.

## Working with the data

| File | Rows | Use |
| --- | ---: | --- |
| [visits.csv](data/visits.csv) | 22,041 | Count visits and identify the visitor, destination, office, date and evidence grade. |
| [visit_variables.csv](data/visit_variables.csv) | 22,041 | Add 55 measures of officials, trips, geography, return travel and reporting. Join one to one on `visit_id`. |
| [reports.csv](data/reports.csv) | 39,937 | Trace the evidence for each visit. Several reports can refer to the same address. |
| [addresses.csv](data/addresses.csv) | 25,210 | Link reports to citations by `url_id`. The file provides 24,694 addresses and retains identifiers for 516 omitted addresses. |
| [domains.csv](data/domains.csv) | 2,108 | Identify the publishing website by `domain_id`. |

The [machine-readable codebook](codebook.csv) covers every column in all 17 data tables. These UTF-8 files use empty fields for missing or inapplicable values. Read dates and identifiers as text. An identifier can retain an older office or date after a correction. Use the substantive fields for analysis.

For example, the following counts reported bilateral visits by direction for the complete years 2013–2025. It excludes visits also identified as multilateral in the linked file. The result contains 10,277 visits.

```python
import pandas as pd

visits = pd.read_csv("data/visits.csv", dtype=str, keep_default_na=False)
extra = pd.read_csv("data/visit_variables.csv", dtype=str, keep_default_na=False)
v = visits.merge(extra, on="visit_id", validate="one_to_one")
bilateral = v.loc[
    v.year.between("2013", "2025")
    & v.official_iso3.ne("")
    & v.host_iso3.ne("")
    & v.event_type.eq("bilateral_visit")
    & v.multilateral.eq("0")
]
counts = bilateral.groupby(["official_country", "host_country"]).size()
print(counts.sort_values(ascending=False).head(10))
```

Count distinct `visit_id` values after joining reports. For example, treating each report as a separate visit would count the US Secretary of Defense's February 2017 stop in South Korea 30 times.

## Interpreting a visit

- **Dates and announcements.** Some records rely on advance notices. The data do not establish that every journey took place. Of 18,916 visits dated to a day, 11,841 have an explicit visit date in the source. For this subset, require `date_precision` equal to `day` and `date_basis` equal to `visit_date` or `visit_date_in_text`. The final year is incomplete.
- **Coverage.** Sources differ by country and year. For 9,008 visits (40.9%), the only identified publishers belonged to the host or a third country. Excluding research databases as publishers reduces this share to 35.4%. A zero may reflect missing reports.
- **Relationships.** Reciprocal visits provide evidence of contact. Classifying formal defence obligations requires treaty evidence. The [country-pair analysis](docs/PAIRS.md) covers visits during 2013–2025 and compares them with treaties during 2013–2018.
- **Validation.** Human coders checked every column in 100 randomly selected entries in version 7 and found no errors in that sample. Version 8 followed a further review of duplicate visits. The [methods](docs/methods.md) describe how language models contributed to collection, coding and validation and distinguish the human review from the separate blind recoding exercise.

## Reproducing the paper

To check all data files and the codebooks against the [release checksums](SHA256SUMS), run `python tests/verify_files.py`. This check uses only the Python standard library.

Use Python 3.12 in a fresh virtual environment. Run the following from the repository root.

```sh
python -m pip install -r requirements.txt
python replicate.py
```

The command creates `results/`, writes the numerical results, draws Figures 1–15 and checks selected counts and estimates against the manuscript. The figures use Times New Roman when installed. The scripts warn and use DejaVu Serif otherwise. The fonts are not distributed here. To produce only numerical results, install `requirements-core.txt` and run `python replicate.py --no-plots`.

**Treaty comparisons require one additional input.** Obtain the [ATOP 5.1 CSV archive](https://www.atopdata.org/data.html) separately, keep the ZIP outside the repository and supply its path to generate Tables 11, 12 and S8.

```sh
python replicate.py --atop ../atop51.zip
```

No script downloads source material. Each run overwrites the files it calculates. Use a fresh results directory when changing options to keep outputs from earlier runs separate.

| Analysis | Script | Guide |
| --- | --- | --- |
| Identifiers, dates, source counts, officer eligibility and duplicate decisions | [checks.py](scripts/checks.py) | [Revision history](docs/methods.md) |
| Tables 1–7, 10 and S1–S3, including partial results for 2 and 6 | [descriptives.py](scripts/descriptives.py) | [Table definitions](docs/tables.md) |
| Validation estimates, audits, list overlap and reporting by year | [validation.py](scripts/validation.py) | [Validation methods](docs/validation.md) |
| Figures 1–13, after running the validation script | [figures.py](scripts/figures.py) | [Inputs and limits](docs/methods.md) |
| Figures 14–15 and optional treaty tables | [pairs.py](scripts/pairs.py) | [Country pairs](docs/PAIRS.md) |
| Comparisons with published results | [verify_results.py](tests/verify_results.py) | Runs at the end of `replicate.py`. |

The public files support analysis of the coded observations. They omit publisher text, full external datasets, private working material and readers' written assessments. The original searches, the human review and the case-by-case judgements in Table S7 cannot be reconstructed from these files. See [the public release notes](docs/methods.md#public-release) for the differences from the research archive.

## Citation and reuse

Caliskan, Cantay. 2026. *Visits abroad by defence ministers and military chiefs, 2000 to 2026*. Version 8. Dataset.

Use [CITATION.cff](CITATION.cff) or [BibTeX](citation.bib). Please also cite the relevant [underlying sources](SOURCES.md), including ATOP if you use the treaty comparison.

The author's original data and documentation are available under [CC BY 4.0](LICENSE.md). The [MIT License](LICENSE-CODE) covers the original scripts. Source publications and third-party data retain their own terms.
