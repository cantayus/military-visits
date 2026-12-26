# Validation data and replication

Run `python scripts/validation.py` from the repository root. The script uses pandas and NumPy and writes CSV files to `results/`. The optional `--data` and `--output` arguments accept alternate directories. Percentages are on a 0–100 scale. Round estimates and interval limits to one decimal place for comparison with the article.

The inputs preserve the comparisons made during collection. They permit recalculation of the reported statistics. They omit the full source texts, search results, reader responses and case narratives. A reader can therefore reproduce the arithmetic but cannot independently repeat every coding judgement from these files.

## Data dictionary

### Published reference lists

Each row of `data/reference_lists.csv` identifies a published list associated with a visit. The combination of `visit_id` and `list_code` is unique. A single visit can appear under several codes. Use `n_sources` from `data/visits.csv` for the total count of distinct source addresses.

| Field | Meaning |
| --- | --- |
| `visit_id` | Identifier in version 8 of the visit data. |
| `list_code` | Reference series selected by the source name or address and the direction of travel. See the table below. |
| `n_urls` | Number of distinct source addresses for the visit matched to this list. A missing visit–list combination has zero matches. |

The original case-sensitive search used the source label and web address together. These are the matching strings. Any one string in a row sufficed. Two different addresses can repeat the same publication.

| Code | Reference source | Country's role | Matching strings |
| --- | --- | --- | --- |
| USA | US Secretary of Defense travel list | Visitor | `history.defense.gov` or `Department of Defense Historical` |
| GBR | UK travel returns | Visitor | `assets.publishing.service.gov.uk` |
| CAN | Canadian travel disclosures | Visitor | `open.canada.ca` |
| JPN | Japanese white papers | Visitor or host | `clearing.mod.go.jp`, `w_paper` or `Defense of Japan` |
| IND | Indian annual reports | Visitor or host | `Annual Report`, `Annual-Report` or `annual-report` |
| CHN | National Defense University database on China | Visitor or host | `ndu.edu` or `National Defense University` |
| ITA | Diplomatic Outreach data on Italy | Visitor | `V562U3` or `Diplomatic Outreach` |

### Search audits

Each row of `data/audit.csv` represents one distinct visit or announcement within a search audit. The first audit supplies 348 rows, the second 366. Both audits used 197 queries. A single query could identify several visits or none. Some visits occurred in both audits.

| Field | Meaning |
| --- | --- |
| `case_id` | Unique audit record. The A prefix identifies the first audit and B the second. |
| `audit_round` | 1 for the first search audit, 2 for the second. |
| `target_version` | Version used for comparison. The first audit used version 3. The second audit is compared retrospectively with version 8. |
| `query` | Position from 1 to 197 within the round of the first query that identified the case. The sequence restarts in round 2. |
| `kind` | `confirmed` when a source describes travel as having occurred, `announced` when the evidence is limited to an announcement. |
| `first_audit` | In round 2, 1 if the first audit had already found the visit, 0 otherwise. Blank in round 1. |
| `period` | Period of the reported visit. The year in the query can differ from the year of travel. |
| `office_class` | Defence minister or military chief, using the broad office groups in the audit. |
| `visitor_region` | Region of the visitor. International organisations form a separate category. |
| `event` | Bilateral or multilateral, as coded in the audit. |
| `visitor_own_sources` | Extent of access to the visitor's own sources during collection. Categories distinguish access to an archive, partial access, single pages, refusal, no response, unusable material, no recorded source and inapplicability for international organisations. |
| `page_date_only` | In round 2, 1 if the page date alone supplied the date, 0 otherwise. Blank in round 1. |
| `rule_match` | 1 if the initial matching rule found a candidate in the target version. |
| `matched` | 1 if the case was matched after adjudication, 0 otherwise. |
| `visit_id` | Link to a matched visit in version 8. Blank for the historical comparison with version 3 and unmatched cases. |

### Blind recoding

Each of the 600 rows in `data/recoding.csv` represents a visit sampled from version 3. Two language models independently read the accessible texts without seeing the dataset entries. This exercise was separate from the human review of 100 entries in version 7. Only an aggregate result is available for that human review.

| Field | Meaning |
| --- | --- |
| `case_id` | Identifier within the version 3 recoding sample. |
| `grade` | Evidence grade A, B or C at sampling. |
| `frame_size` | Total eligible observations in this grade before sampling. The value repeats within a grade. |
| `outcome` | `read` if both readers could use the text, `unreachable` for a host that could not be reached, `refused` for restricted access, `missing` for a missing page, `empty` for no readable text, or `connection_error`. |
| `date_basis` | Basis of the visit date as recorded in version 3. Figure 7c combines `visit_date` and `visit_date_in_text` as explicit dates. |
| `r1_pair`, `r2_pair` | Agreement on the visitor and host in the correct direction. |
| `r1_office`, `r2_office` | Agreement on the broad office group. |
| `r1_name`, `r2_name` | Name agreement where both records supply a name. |
| `r1_city`, `r2_city` | City agreement where both records supply a city. |
| `r1_event`, `r2_event` | Agreement on event type where both records classify it as bilateral or multilateral. |
| `r1_day_gap`, `r2_day_gap` | Absolute start-date difference in days, including zero for an exact match. |
| `r1_overlap`, `r2_overlap` | Whether the reported intervals overlap. |

The prefixes `r1` and `r2` indicate the first and second readers. Agreement fields use 1 for agreement and 0 for disagreement. A blank means a comparison was unavailable. Fields other than the country pair require a matched pair. Name and city comparisons use the matching rules in the article. Raw name tokens and extracts are omitted.

## Interpreting the output

- **Figure 7 and Table S4.** `recoding_funnel.csv` counts retrieval outcomes by grade. `recoding_agreement.csv` reports matches (`k`) among comparable observations (`n`) and 95% Wilson intervals. The grade-specific rows concern the country pair. Inaccessible pages contribute to the retrieval totals alone.
- **Figure 8 and Tables S5a and S5b.** `list_overlap.csv` uses bilateral visits during 2010–2025. The `listed` denominator comprises visits on a reference list. The `elsewhere` denominator comprises visits with another source, limited to years with at least three listed visits for that direction and office group. A year span can contain gaps. Each comparison requires at least 30 observations and uses a 95% Wilson interval.
- **Publisher origins.** `publisher_origins.csv` counts one observation per visit. `outside_only` combines host-only and third-party-only cases. The denominator includes visits with unidentified publishers. `database_included` records whether research databases contribute their publishers' affiliations.
- **Figure 9.** `capture.csv` covers bilateral visits in grades A and B during 2013–2025. Countries qualify if their domestic sources document at least 20 visits in each role. With visitor count V, host count H and overlap B, the Chapman estimate is `(V + 1)(H + 1)/(B + 1) − 1`. The estimated share divides the union by that unrounded estimate. The 95% intervals use 2,000 resamples of ordered country pairs with seed 1. The main comparison excludes research databases. `capture_by_origin.csv` uses a minimum of 25 visits documented by hosts and Wilson intervals. Reporting by the two sides can be dependent, which limits interpretation of the estimate.
- **Figure 10.** `reporting_by_year.csv` gives annual totals, coverage and completeness. `long_running_countries.csv` identifies domestic publishers' countries with reports in at least 22 of the 24 years from 2002 to 2025. A visit with qualifying coverage on both sides contributes once. The annual series preserves the original literal comparison of organisation labels, so `European Union` and `EU` differ here. The full-file publisher comparison treats them as equivalent.
- **Figure 11d and date checks.** `publication_lags.csv` counts reports published from ten days before to fifteen days after a visit with a day-level `visit_date`. Negative differences indicate earlier publication. `date_checks.csv` also compares earliest and latest day-level start dates across distinct domains for reports classified as `visit date in a table or report`.
- **Table 9 and Table S6.** `audit_summary.csv` includes confirmed visits and excludes those already identified in the first audit from the second comparison. Sensitivity rows vary these criteria. The 95% percentile intervals resample all 197 query positions with replacement 5,000 times, with seed 20261224. Resamples with no observations in a subgroup are omitted for that subgroup only. The results describe visits found by these searches.
