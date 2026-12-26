# Collection, validation and revisions

## What qualifies as a visit

The study covers reported travel abroad by defence ministers, national chiefs of defence and heads of the army, navy and air force. Eligibility for these offices depends on the post held at the time. Other officers qualify at four-star rank or its equivalent, including certain commands conventionally held at that rank. A deputy, vice chief or chief-designate needs a separate qualifying post. The study excludes junior defence ministers, service secretaries and attachés. A head of government or state qualifies when travelling as defence minister.

A journey must involve physical travel abroad. Telephone calls, online meetings and domestic meetings fall outside the definition. Announcements were retained when they were the only available evidence. A date on a press release may refer to publication, and several websites can reproduce a single release.

## How the reports were collected

The searches took place on 21–24 December 2026. The last eligible travel date was 22 December.

1. **Country searches.** Five rounds covered 197 jurisdictions. An extra Portuguese query for São Tomé and Príncipe brought the initial count to 986. The first three rounds were ranked together, and the highest-scoring result for each jurisdiction went to review. Another 54 queries followed up on sparse results. These searches produced 12,336 listings. Separately, 3,358 queries covered regional and thematic sources.
2. **Archive searches.** The study used official travel and expense tables, defence white papers, research databases, ministry and press archives and a daily news index. Where a list was available, the search covered all accessible rows. Searches of narrative reports combined office titles, terms for travel and references to foreign places. Dates, names and stops were coded separately for each person and destination.
3. **Website searches.** Sitemaps, publisher interfaces and downloadable tables supplied additional records. Access checks covered site rules and available listings. Titles and addresses helped locate reports. The text supplied further evidence where a title alone left the office, destination or date unclear. Only a consolidated record of these searches survives.
4. **Linkage and review.** The initial comparison required the same direction of travel and agreement on the office or name. The usual interval between stays was at most four days. Matching names or a publication date with an unknown name allowed six days. Matching names together with a publication date allowed ten. Coarser dates were compared at their available precision. The review gave priority to names stated in the source and explicit dates of travel.
5. **Additional searches.** A December update, extra reports found during linkage and a first audit preceded three rounds targeting gaps in country and period coverage. The rounds covered 15, 12 and 19 sources or groups, respectively. Each round compared new candidates with the file at its outset, allowing six days for a match or twelve days for approximate dates. The audit comparisons are documented in [Validation](validation.md).

Reports were grouped into records within each search. Of 35,522 records, 28,472 concerned eligible visits in the study period, 5,447 concerned other senior officers, 864 predated 2000 and 739 were excluded. Linking the eligible records across searches produced 22,041 entries after review. A report is a source observation, so a travel table can supply reports for several visits.

Language models carried out parts of the searching, extraction, office classification, record linkage, calculation of derived measures and search audits. Two other models independently recoded accessible material for a sample of 600 entries from version 3 without seeing the existing entries. They could both read the evidence in 326 cases. The released comparisons record agreement, time differences and access outcomes. No model responses or source passages are included.

## What changed before version 8

**Source counts.** The review of version 6 identified 222 entries for which the recorded count differed from the number of distinct addresses in the catalogue of reports. Restoring 62 links resolved 43 cases. Recounting the remaining 179 raised 175 counts and lowered four. The [source review](../data/source_review.csv) includes changes to ordering and publication labels as well. Its revised counts describe that stage of the research. For version 8, count distinct `url_id` values by `visit_id`.

**Eligibility.** The [officer review](../data/officer_review.csv) covers 1,765 decisions, including all 1,749 entries initially classified as other four-star officers. It corrected or supplied ranks for 227 retained visits, transferred 253 entries outside the main series and restored three. Two additional entries described visits already in the data. Version 7 contained 22,152 entries.

**Human review.** Coders examined every column of 100 randomly selected entries in the final version 7 data. The author reports that they found no errors. There is no individual coding log in this release. This check concerns the sampled entries and cannot establish how many visits went unreported.

**Duplicate review.** Two accounts of US visits to Israel prompted a review across all country pairs. The comparison allowed different offices and considered overlapping stays or dates up to 14 days apart, wider intervals for recurring names or links, and the reverse direction within four days. The review combined 110 additional entries with 108 visits. The differences concerned office in 57 cases, date or repeated reporting in 44 and direction of travel in nine. Removing one domestic meeting left 22,041 entries.

[The crosswalk](../data/merges.csv) links retired identifiers to the records retained in version 8. Five matches rest on indirect evidence. Treating those as separate visits would give 22,046 observations. The 229 records with `unresolved_link` refer to 120 possible pairs that remain separate. The April 2021 announcement of Aviv Kohavi's trip to the United States remains in the data with `postponement_recorded` equal to 1. That flag identifies this documented case and cannot identify every uncompleted trip.

## Public release

The public edition retains every version 8 visit identifier, the original direction of travel, the recorded dates, the office categories, the evidence grades and all 39,937 report links. The main table has 37 fields. The linked table contains the key and all 55 derived measures. The [codebook](../CODEBOOK.md) describes the released fields.

- The public tables omit article text, headlines, working notes, individual assessments, search result text and downloaded databases. Five flags indicate whether the original record included a counterpart, purpose, excerpt, locator or note. Source and name-provenance labels are standardised.
- Each distinct address has a stable key in this edition. Of 25,210 addresses, 24,694 appear in full. The rest have blank links because of their format, domain, unusual parameters or possible access information. At least one address is available for 21,804 visits. A URL may have changed or expired. A different URL need not identify an independent publication.
- For two reports pointing to `U20491`, the original parser interpreted the start of a filename as 31 November 2025. The public table leaves `url_date` empty for those reports. The report dates and dates of travel are unchanged.
- The archive gap histogram and search summaries replace individual source texts and query histories. Figures 1–4 use those totals alongside report links and the country coverage log. Figures 5–6 and 12–13 use visit records. Figures 7–11 use the recoding, reference-list, report and visit data. See the [validation guide](validation.md) for the assumptions and denominators. The final two figures use [annual bilateral counts](PAIRS.md).
- The supplied scripts reproduce the published analyses from coded data. They cannot recover the text of withheld reports, reclassify the original search results or repeat individual judgements. The public tables do not contain the separate series for excluded officers, junior ministers or pre-2000 visits.

The source acknowledgements and terms of use are in [SOURCES.md](../SOURCES.md).
