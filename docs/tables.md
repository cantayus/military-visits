# Descriptive tables

Run `python scripts/descriptives.py` from the repository root. The script reads the CSV files in `data/` with pandas and writes the following files to `results/`. The table numbers refer to manuscript version 12, which uses version 8 of the visit data.

| Paper | Output | What the script calculates |
| --- | --- | --- |
| Table 1 | `table_01.csv` | Visits by the current office category. The office embedded in an identifier can reflect an earlier classification. |
| Table 2 | `table_02.csv` | Selected counts for country searches, targeted regional searches and supplementary searches. |
| Table 3 | `table_03.csv` | Records collected, eligible records, visits covered, new visits and visits unique to each stage. |
| Table 4 | `table_04.csv` | Earliest and latest visit year, visits supported and visits exclusive to each archive group. |
| Table 5 | `table_05.csv` | Visits made and received by the 19 jurisdictions discussed in the paper, across all sources and years. |
| Table 6 | `table_06.csv` | Counts for the 11 types of material represented in the public files or intake totals. |
| Table 7 | `table_07.csv` | Recorded and blank values, shares recorded and rounded percentages for every field with a percentage in the paper. |
| Table 10 | `table_10.csv` | Visits, distinct partners, reciprocity, domestic source shares and leading partners in each direction, 2013–2026. |
| Table S1 | `table_s1.csv` | Access status, years and visit counts for all 202 entries in the country log. |
| Table S2 | `table_s2.csv`, `table_s2_totals.csv` | Years, records coded, supported visits and new visits by supplementary source, with totals for each round. |
| Table S3 | `table_s3.csv` | Queries, result listings, distinct URLs, visits first matched and visits per 100 queries. |
| Figure 3a | `jurisdiction_access.csv` | Counts for the five access categories in the 197 search jurisdictions. |

The script also writes `offices_by_year.csv` with annual counts for the six office categories. See [Validation](validation.md) for the analyses underlying Tables 8, 9 and S4–S6 and [Bilateral visits](PAIRS.md) for Tables 11, 12 and S8. The separate human review described in Table 8 and the case narratives in Table S7 cannot be reconstructed from the public files.

## Counting visits and sources

A visit may have several reports. Table 3 counts a visit once per stage and once in the overall total. The first collection in identifier order receives credit for a new visit. A visit is unique to a stage if every report comes from that stage. Table 4 applies the same exclusivity rule to the archive group, considering reports from all stages. Table S2 counts a visit once per source entry, so the sum can exceed the number of distinct visits in a round.

The search records preserve aggregate counts. Table S3 uses `first` to credit each matched visit to its earliest round. The total for distinct URLs sums addresses within rounds. A URL in two rounds counts twice. The public files do not contain all search results needed to calculate a deduplicated URL count across rounds.

## Coverage and direction

Table S1 takes access status from the country log. The script recalculates years and visit counts from report dates, source types, domains and visit identifiers, and checks them against the log. An official source can report a visit involving other countries. The last column counts only the jurisdiction’s own outbound visits documented by one of its official sources.

The log treats defence ministries, military headquarters, armed forces, government departments, public data portals, official news agencies and embassies as official sources. It excludes certain copies of national publications hosted elsewhere. The function `country_log` lists the domains and source countries used for those exclusions. NATO appears as an origin in the log. Its reports fall under multilateral organisations, outside the official national source categories.

Figure 3a excludes NATO, French Polynesia, Guam, New Caledonia and the Turks and Caicos Islands. Single pages count as partial access. Sites that yielded nothing usable and those that gave no answer form one category. The figure describes access during data collection.

Table 10 includes all visit types and counts NATO and the European Union as distinct origins. The domestic share is the percentage of outbound visits with at least one report from the visiting country. Rankings use the number of visits in the specified direction, with total visits in both directions breaking ties.

## Scope of the public files

Table 2 describes the collection procedure. Only selected search counts are available for replication. Table 6 omits initial selection decisions, website error logs, earlier changes, supplementary visit files and original audit query totals. A record associated with an excluded class of officials can be one of several accounts of a single visit. Intake counts therefore cannot recover the number of distinct visits in those supplementary files.

Table 7 uses presence indicators for the host counterpart, purpose, evidence excerpt, source locator and notes. The indicators preserve the published completeness measures without disclosing the underlying text. The released country log omits the original narrative descriptions of site access and alternative sources.
