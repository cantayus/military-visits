# Military visits, 2000–2026

## How to read the data

Version 8 records 22,041 visits or announced visits by defence ministers and senior officers. The observation period ends on 22 December 2026. The last year is incomplete. Sources differ substantially across countries and years. An empty country pair can reflect a gap in reporting. The file includes 10,262 ministerial visits and 11,779 by officers. Visitors represented 176 countries, NATO or the European Union. Destinations include 195 countries and territories. A visit alone does not establish a military alliance.

Use [visits.csv](data/visits.csv) for counts of visits. Join [visit_variables.csv](data/visit_variables.csv) by `visit_id` to add individual histories, geography, membership and reporting measures. Joining [reports.csv](data/reports.csv) repeats visits that have several reports. For example, count distinct `visit_id` values after selecting reports from a particular country.

All files are comma-separated UTF-8 text with a header row. Read identifiers, country codes and dates as strings. Empty fields represent missing or inapplicable information. Flags use 1 for yes and 0 for no. The two fields `named` and `is_defence_minister` use the words `yes` and `no`. A vertical bar separates list entries unless otherwise noted.

[codebook.csv](codebook.csv) gives the column order, key fields, row counts, number of blanks and number of distinct nonempty entries. It lists observed categories and date formats, the limits of numeric values, and the individual terms in the event and language lists. A range does not imply that every value occurs. The key indicator marks each field needed to identify a row, including each part of a composite key. The single-row search totals have no key.

### Contents

- [Visits](#visits) and [derived measures](#derived-measures)
- [Reports](#reports), [addresses](#addresses), [domains](#domains) and [collections](#collections)
- [Intake](#intake), [coverage](#coverage), [archive gaps](#archive-gaps), [search rounds](#search-rounds) and [search totals](#search-totals)
- [Source counts](#source-counts), [officer eligibility](#officer-eligibility) and [merged records](#merged-records)
- [Reference lists](#reference-lists), [search audits](#search-audits) and [recoding](#recoding)

## Visits

[visits.csv](data/visits.csv) contains 22,041 rows. One row per visiting official and host on a reported occasion. The key is `visit_id`.

A visit to several countries contributes a row for each host. Officials travelling together can each contribute a row. The visiting side is the country or organisation represented by the official. The host is the destination, including the location of a multilateral event.

The date records the best available evidence. `visit_date` and `visit_date_in_text` denote stated dates. A report can announce future travel. `publication_date` uses the publication day as a proxy, while `source_date` leaves the kind of date open. Other codes identify activities, meetings, travel windows, calendar inferences or periods. Equal start and end dates indicate a single recorded date. They supply no independent evidence about the length of stay. Use `date_precision` when selecting day-dated visits. One Norwegian visit to Germany has `2024-02-17` in the date fields but retains month precision.

Eligibility follows office for ministers, heads of defence and service chiefs. The remaining category covers other qualifying four-star officers and equivalents. A service chief may hold a lower rank. The international posts include the chairs of the NATO and EU military committees and the Supreme Allied Commander Europe (`saceur`).

Grade A generally denotes official or curated material, or distinct addresses in different collections. Grade B includes full articles, systematically extracted releases, corrected entries and corroborated headlines. Grade C denotes evidence from a single headline. These grades describe the evidence used for coding.

The `v1` and `expansion` fields preserve comparisons with two earlier lists from the original and expanded country searches. Both use the same visiting side and host, in that order, across all offices. The comparisons predate later corrections. The earlier lists and the underlying narrative fields are omitted.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `visit_id` | identifier | Unique visit key. Read dates and offices from their columns because some identifiers predate corrections. |
| `year` | year | Calendar year of the recorded start. |
| `date_start` | date | First date or period assigned to the visit. |
| `date_end` | date | Last date or period assigned to the visit, including any wider travel window. |
| `date_precision` | category | Smallest time unit recorded. A quarter uses its first and last months as bounds. |
| `date_basis` | category | Evidence or inference used to assign the visit dates. |
| `official_iso3` | code | Three-letter country code for the visiting side. XKX denotes Kosovo. Blank for NATO and European Union office holders. |
| `official_country` | text | Country or organisation represented by the visitor. |
| `host_iso3` | code | Three-letter code of the destination country or territory, including XKX for Kosovo. |
| `host_country` | text | Name of the destination country or territory. |
| `host_city` | text | Reported locality, including bases and islands. A semicolon separates multiple localities. Blank when the locality is unknown. |
| `official_name` | text | Name as recorded or inferred from office and tenure. Spelling and transliteration can vary. Blank when no individual was identified. |
| `named` | category | Whether the record gives a name, including an inferred name. |
| `name_basis` | category | How the name was obtained, including direct statements, headlines, tenure and adjacent dated records. Blank when unnamed. |
| `rank` | category | Military rank reported or inferred for the visitor. Titles retain national distinctions. Blank when unrecorded or inapplicable. |
| `category` | category | Broad office of the visitor, including the residual four-star category. |
| `sub_category` | category | More specific appointment, such as chief of general staff or combatant commander. |
| `is_defence_minister` | category | Whether the visitor held the ministerial office. Other eligible visitors form the officer group. |
| `event_type` | category | Setting of the reported visit. Mixed cases combine settings. Unknown means the setting could not be determined. |
| `evidence_type` | category | Form of the principal evidence, such as a travel return, headline or official report. |
| `source_type` | category | Publisher or institution supplying the principal evidence. |
| `n_sources` | count | Distinct source addresses linked to this visit, including withheld addresses. A repeated address counts once. |
| `unresolved_link` | list | Other visit identifiers retained separately despite a possible match on direction, office, date proximity and compatible names. Blank when no possible match remains. |
| `v1_in_30_days` | count | Entries in the original country search list within 30 days on either side of the recorded date. |
| `v1_same_dyad_year` | flag | 1 if the original list contains this direction in the same calendar year. |
| `expansion_in_30_days` | count | Entries in the expanded country search list within 30 days on either side of the recorded date. |
| `expansion_same_dyad_year` | flag | 1 if the expanded list contains this direction in the same calendar year. |
| `new_to_both` | flag | 1 if both 30-day counts are zero, even if a list contains another visit that year. |
| `grade` | category | Grade A generally indicates official, curated or cross-collection evidence, B includes articles, extracted releases, corrections and corroborated headlines, and C indicates a single headline. |
| `counterpart_recorded` | flag | 1 if a host counterpart was recorded in the underlying data. |
| `notes_recorded` | flag | 1 if the underlying entry included a note. |
| `locator_recorded` | flag | 1 if the source had a recorded page, release number, reference or comparable locator. |
| `purpose_recorded` | flag | 1 if a statement of purpose was recorded. |
| `excerpt_recorded` | flag | 1 if the entry had a supporting passage. |
| `primary_url_id` | identifier | Principal source address. Join to url_id in addresses.csv. |
| `probable_match` | flag | 1 if the retained visit absorbed at least one record judged a probable match. |
| `postponement_recorded` | flag | 1 for the April 2021 Israeli visit to the United States later reported postponed. Zero gives no assurance that travel occurred. |

## Derived measures

[visit_variables.csv](data/visit_variables.csv) contains 22,041 rows. One row per visit in visits.csv. The key is `visit_id`.

A named official’s day-dated visits form a possible trip when each successive start falls no more than two days after the latest end in the sequence and within 30 days of the first start. The sequence must include at least two hosts. Overlapping dates can describe a common travel window. A tie is resolved by visit identifier, so stop order can differ from the itinerary.

Counts and return intervals use the full file, including all offices and event types. For these calculations, a month or year begins on its first day. A return means a visit in the opposite direction on a different date by any eligible official. Such visits may be unrelated. Near the end of the series a full year of follow-up is unavailable.

Membership refers to the recorded start date. Officials serving NATO or the European Union carry the corresponding membership flag. Armenia remains coded as a party to the Collective Security Treaty during its suspension of participation. A shared membership flag describes one organisation. It does not measure all defence commitments.

The topic indicators use keyword searches in the English text retained for 11,793 visits. Several topics may occur together. Zero means that the available text had no matching term. The files omit the underlying passages. The final five fields document the origins of individual values. The source history is sometimes incomplete or survives a subsequent edit, so use the substantive fields or their recorded indicators to measure completeness. For example, 64 visits have a city basis but no locality, one has a locality without a basis, and 78 visits identify the visitor by name without an extended name basis.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `visit_id` | identifier | Visit key shared with visits.csv. |
| `person_id` | identifier | Visiting country or organisation and normalised name. Homonyms may share a key and variant spellings may split a person across keys. Blank for unnamed visitors. |
| `person_visit_number` | count | Sequence number for this person, starting at 1, ordered by start date and then visit identifier. Blank for unnamed visitors. |
| `person_visits_total` | count | Number of visits for this person in the full file. Blank for unnamed visitors. |
| `trip_id` | identifier | Identifier for an inferred trip to multiple hosts. Blank outside the qualifying sequences. |
| `trip_stop` | count | Position of the visit in that sequence, starting at 1. Repeat stops count separately. Blank outside the qualifying sequences. |
| `trip_countries` | list | Distinct host codes in order of first appearance in the sequence. Blank outside the qualifying sequences. |
| `trip_n_countries` | count | Number of distinct hosts in the inferred trip. Blank outside the qualifying sequences. |
| `duration_days` | days | Inclusive span of distinct day-level start and end dates. This can cover a whole tour. Blank for equal dates or lower precision. |
| `sender_region` | category | UN geographical subregion of the visiting country. Blank for international posts. |
| `sender_continent` | category | Continent of the visitor. America includes North and South America and the Caribbean. Blank for international posts. |
| `sender_cow_code` | code | Correlates of War numeric code assigned to the visiting country. Blank for international posts. |
| `host_region` | category | UN geographical subregion of the host. |
| `host_continent` | category | Continent of the host, using the same groups as for the visitor. |
| `host_cow_code` | code | Correlates of War numeric code assigned to the host. Blank for the Vatican, Palestinian Authority, New Caledonia, Guam, Turks and Caicos Islands and French Polynesia. |
| `sender_nato` | flag | 1 if the visiting country belonged to NATO on the start date or the visitor held a post in that organisation. |
| `host_nato` | flag | 1 if the host belonged to NATO on the start date. |
| `sender_eu` | flag | 1 if the visiting country belonged to the European Union on the start date or the visitor held a post in that organisation. |
| `host_eu` | flag | 1 if the host belonged to the European Union on the start date. |
| `sender_asean` | flag | 1 if the visiting country belonged to the Association of Southeast Asian Nations on the start date. |
| `host_asean` | flag | 1 if the host belonged to the Association of Southeast Asian Nations on the start date. |
| `sender_csto` | flag | 1 if the visiting country was a party to the Collective Security Treaty on the start date. |
| `host_csto` | flag | 1 if the host was a party to the Collective Security Treaty on the start date. |
| `sender_gcc` | flag | 1 if the visiting country belonged to the Gulf Cooperation Council on the start date. |
| `host_gcc` | flag | 1 if the host belonged to the Gulf Cooperation Council on the start date. |
| `both_nato` | flag | 1 if both NATO indicators equal 1. |
| `both_eu` | flag | 1 if both European Union indicators equal 1. |
| `city_lat` | decimal | Latitude of the coded destination in decimal degrees, positive north. Coordinates draw on GeoNames and manual coding of bases and islands. Blank where no location could be assigned. |
| `city_lon` | decimal | Longitude of the coded destination in decimal degrees, positive east. Blank where no location could be assigned. |
| `event_name` | list | Recognised meetings or event series identified from text and context, including the host. Blank when no series was identified. |
| `multilateral` | flag | 1 if event_type is multilateral_event or at least one event name was assigned. |
| `text_english` | flag | 1 if English text was available for the topic searches. |
| `topic_arms_industry` | flag | 1 if the text mentions arms sales, the defence industry or an arms fair. Blank when text_english is 0. |
| `topic_exercise` | flag | 1 if the text mentions a military exercise. Blank when text_english is 0. |
| `topic_agreement` | flag | 1 if the text mentions a signing or memorandum. Blank when text_english is 0. |
| `topic_own_troops` | flag | 1 if the text mentions a visit to the visitor’s own deployed forces. Blank when text_english is 0. |
| `topic_training` | flag | 1 if the text mentions training or a military academy. Blank when text_english is 0. |
| `topic_counterterrorism` | flag | 1 if the text mentions terrorism or counterterrorism. Blank when text_english is 0. |
| `topic_maritime` | flag | 1 if the text mentions maritime security, piracy, warships or port calls. The word navy alone does not qualify. Blank when text_english is 0. |
| `topic_peacekeeping` | flag | 1 if the text mentions peacekeeping or a peacekeeping mission. Blank when text_english is 0. |
| `dyad_visit_number` | count | Cumulative visits in this direction through the recorded start, including every visit tied on that date. |
| `days_to_next_return_visit` | days | Days until the first strictly later visit in the reverse direction. Blank if none appears later. |
| `days_since_last_return_visit` | days | Days since the last strictly earlier visit in the reverse direction. Blank if none appears earlier. |
| `returned_within_365_days` | flag | 1 if a visit in the opposite direction occurs 1 to 365 days later. Zero includes cases with incomplete follow-up. |
| `source_side` | category | Affiliation of publishers, including research databases. Both means that each side has a source. Visitor or host identifies the sole represented side. Other publishers may also report. Third party means only outside publishers were identified. Not identified means no publisher affiliation was assigned. |
| `n_reports` | count | Rows linked to the visit in reports.csv, allowing repeated addresses. |
| `n_collections` | count | Distinct collection identifiers among the linked reports. |
| `n_source_domains` | count | Distinct website domains among the linked reports. |
| `source_languages` | list | Distinct two-letter language codes in the linked reports, sorted alphabetically. Blank when all language codes are missing. |
| `days_between_first_and_last_report` | days | Range of day-level record dates. Zero includes a single dated report. These dates may refer to different kinds of events. Blank if no report has day precision. |
| `date_quality` | category | Summary of the basis and precision of the start date. Kind not recorded indicates that the exact meaning of the date is uncertain. |
| `host_city_basis` | category | How the locality was identified, including city-state assignments. Blank if no method was recorded. |
| `rank_basis` | category | How the rank was reported, inferred from nearby dates or checked against an appointment. Blank if no method was recorded. |
| `host_counterpart_basis` | category | Origin of the host counterpart information. Blank if no method was recorded. |
| `purpose_basis` | category | Origin of the recorded purpose of travel. Blank if no method was recorded. |
| `official_name_basis` | category | Additional history of the name assignment, including appointment lists and corrections. See also name_basis in visits.csv. Blank if no method was recorded. |

## Reports

[reports.csv](data/reports.csv) contains 39,937 rows. One row per source record linked to a visit. The key is `visit_id` and `report_number`.

Several records can cite the same web address, and a single document can describe many visits. Use `url_id` to distinguish addresses and `domain_id` to distinguish websites. Neither measure establishes editorial independence. The record dates preserve the original dating conventions. Publication lags require separating dates of publication from dates of travel.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `visit_id` | identifier | Visit described by this record. |
| `report_number` | integer | Sequence within the visit, starting at 1. Reports added by later merges follow those of the retained visit. The sequence need not follow publication dates. |
| `record_date` | date | Date assigned in the source record. Interpret with record_date_kind. Blank for additional addresses lacking a date. |
| `record_date_end` | date | End of a separately reported interval. Blank if the record supplies no distinct end. |
| `record_date_precision` | category | Time unit of the source date. Blank where record_date is missing. |
| `record_date_kind` | category | Whether the date refers to travel, an activity, publication, a mixture of these, or an undated additional source. |
| `url_date` | date | Calendar date inferred from the web address. This is a clue to publication timing only. Blank if no valid date could be extracted. |
| `source_type` | category | Publisher or institutional source of this report. Blank when no type was recorded. |
| `source_country` | code | Country, territory or organisation of the publisher, using three-letter country codes, NATO or EU. Blank if the publisher could not be assigned. |
| `language` | code | Estimated two-letter language code for retained text. Some assignments use publisher information. Blank if the available information was insufficient. |
| `collection_id` | identifier | Collection of origin in collections.csv. |
| `domain_id` | identifier | Website identifier in domains.csv. |
| `url_id` | identifier | Source address identifier in addresses.csv, including withheld links. |
| `stage` | category | Stage of collection described in collections.csv. |
| `archive_group` | category | Archive series or grouping within the archive stage. Blank outside that stage. |

## Addresses

[addresses.csv](data/addresses.csv) contains 25,210 rows. One row per distinct original source address. The key is `url_id`.

The file retains 24,694 public links. Identifiers preserve the count of distinct addresses when links are omitted. Some links were withheld because of their format, host, parameters or possible personal or access information. A listed link may have moved, expired or require access. The linked publications remain subject to their own terms. See [source acknowledgements](SOURCES.md).

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `url_id` | identifier | Address key used by reports.csv and by primary_url_id in visits.csv. |
| `public_url` | text | Source address available for public citation. Blank for 516 withheld addresses. |

## Domains

[domains.csv](data/domains.csv) contains 2,108 rows. One row per website domain. The key is `domain_id`.

A publisher may operate several domains, and a single domain may host several publishers.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `domain_id` | identifier | Website key used in reports.csv. |
| `domain` | text | Host name recorded for the source, including a port where retained. |

## Collections

[collections.csv](data/collections.csv) contains 52 rows. One row per collection of source material. The key is `collection_id`.

The first six collections cover country searches, archives, website searches, the December update, additional reports found while linking records and the first search audit. The remaining collections belong to three supplementary rounds. A span of years can contain gaps.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `collection_id` | identifier | Code in collection order, C01 through C52. |
| `stage` | category | Broad stage of collection. The round codes identify supplementary searches. |
| `description` | text | Name or description of the search or source series. |
| `records_coded` | count | Records coded in this supplementary collection before consolidation. Blank for the first six collections. |
| `years_covered` | text | Reported search period or, where specified, the dates represented by the records coded. Blank for the first six collections. |

## Intake

[intake.csv](data/intake.csv) contains 9 rows. One row per stage before consolidation across collections. The key is `stage`.

The four outcome columns partition 35,522 input records. Of these, 28,472 were eligible for the principal file. Several inputs can describe the same visit. These counts precede merging across collections, and the stages differ in the extent of earlier grouping.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `stage` | category | Stage shared with collections.csv and reports.csv. |
| `eligible` | count | Input records linked to eligible visits in the public file. |
| `other_officers` | count | Records assigned to senior officers outside the main office or rank criteria. |
| `before_2000` | count | Records assigned to the period before 2000. |
| `excluded` | count | Other records set aside during review. |

## Coverage

[coverage.csv](data/coverage.csv) contains 202 rows. One row per country, territory or organisation in the coverage log. The key is `country`.

The log includes NATO and omits the European Union. It therefore accounts for 22,000 outgoing visits, excluding 41 by EU officials. The 202 rows do not define the universe of countries searched. Own sites include ministries, military headquarters, the armed forces, other government publishers, official news agencies and embassies. The count excludes certain copies held in outside archives. Access status concerns the sources examined during collection and may differ from their availability today.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `iso3` | code | Country or territory code used in the visit data. Blank for NATO. |
| `country` | text | Country, territory or organisation covered by this entry. |
| `reading_status` | category | Extent of access to the jurisdiction’s own sources, from a readable archive to no recorded source. |
| `first_year` | year | Earliest dated report year among qualifying own sources. Blank when no qualifying dated report exists. |
| `last_year` | year | Latest dated report year among qualifying own sources. Blank when no qualifying dated report exists. |
| `visits_from_own_sites` | count | Distinct visits appearing in the jurisdiction’s own sources, irrespective of who travelled. |
| `visits_by_its_officials` | count | Visits made by officials representing the jurisdiction. |
| `visits_hosted` | count | Visits with the jurisdiction as destination. |
| `visits_by_its_officials_from_own_sites` | count | Visits made by the jurisdiction’s officials that also appear in its own sources. |

## Archive gaps

[archive_gaps.csv](data/archive_gaps.csv) contains 63 rows. One row per interval or boundary category. The key is `gap_days`.

This distribution covers 21,798 day-dated archive observations before linkage. Each sequence groups records by visiting side, host and broad office. Different people may hold the same office. The intervals concern successive observations and can include repeated reporting of one trip.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `gap_days` | days | Days from the preceding observation. −1 denotes the first in a sequence, 0 the same day and 61 all intervals of 61 days or longer. |
| `reports` | count | Number of archive observations in this interval or boundary category. |

## Search rounds

[search_rounds.csv](data/search_rounds.csv) contains 6 rows. One row per round of country searches. The key is `round`.

G1 to G5 cover five rounds for 197 jurisdictions. G4 includes one repeat query. Focused covers 54 follow-ups. The visit counts compare the addresses in returned listings with those linked to version 8. Matching ignores case, the protocol, an initial www and trailing slashes, retaining query strings. Totals of distinct addresses by round count an address again in each round where it appears. The sum is 10,333, compared with 9,284 different addresses across all rounds.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `round` | category | Round in the order G1 through G5, followed by Focused. |
| `queries` | count | Queries submitted in this round. |
| `visits` | count | Distinct visits linked by address to a result of this round, including visits matched in earlier rounds. |
| `first` | count | Distinct visits whose earliest matching round was this one. The six counts sum to 1,928. |
| `result_listings` | count | Result entries returned in the round, including repeated addresses. |
| `distinct_urls` | count | Distinct exact web addresses within this round, before normalisation for matching. |

## Search totals

[search_totals.csv](data/search_totals.csv) contains 1 row. One row summarising the search logs.

The counts use different units. Regional searches sometimes repeated country queries. The website and archive figures describe groups of sources.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `result_listings` | count | All listings in the country searches, including follow-ups and repeats. |
| `regional_queries` | count | Query entries across 23 regional and thematic groups, including repeats. |
| `website_groups` | count | Groups of official websites and news outlets distinguished in the archive export. Several may use the same host name. |
| `archive_series` | count | Additional archive series counted separately from the website groups. |

## Source counts

[source_review.csv](data/source_review.csv) contains 2,353 rows. One row per entry reviewed during the transition from version 6 to version 7. The key is `review_id`.

The source review preceded the officer review. These two historical reviews use local identifiers, so join them to the current visits by `visit_id` and exclude blank keys before joining. In 222 cases the count in version 6 differed from the distinct addresses in its report records. Adding 62 omitted links resolved 43 cases. Recounting raised 175 totals and lowered four. The other entries document changes in source order or publisher labels. Later exclusions and mergers can change the count again. Use `n_sources` in visits.csv for version 8.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `review_id` | identifier | Key local to this review. |
| `visit_id` | identifier | Corresponding version 8 visit. Earlier entries can map to the same current visit. Blank for nine records without a current visit. |
| `v6_count_mismatch` | flag | 1 if the two version 6 counts differ. |
| `v6_n_sources` | count | Number of sources stated in the version 6 visit record. |
| `v6_distinct_report_urls` | count | Distinct nonempty web addresses in the linked version 6 reports before reconciliation. |
| `revised_n_sources` | count | Distinct source addresses after reconciliation and before the officer review. |
| `reports_added` | count | Missing report links restored in this review. |
| `labels_repaired` | flag | 1 if publisher labels were repaired. |

## Officer eligibility

[officer_review.csv](data/officer_review.csv) contains 1,765 rows. One row per officer record reviewed for version 7. The key is `review_id`.

The review covered all 1,749 entries formerly classified as other four-star officers and 16 other cases. Retention can reflect the rank already on record. Count `rank_changed` among `retained` rows to recover the 227 corrected or completed ranks. Changes among excluded or combined records answer a different question.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `review_id` | identifier | Key local to the officer review. |
| `visit_id` | identifier | Version 8 visit to which the reviewed record belongs. Blank for 253 excluded records. |
| `decision` | category | Retained in the main data, excluded from scope, restored to the main data, or combined with another entry. |
| `basis` | category | Ground for the decision, including rank, command, substantive office or evidence of the same visit. |
| `original_category` | category | Office group before the eligibility review. |
| `category` | category | Office group after this review. Other senior officers fall outside the main file. |
| `rank_changed` | flag | 1 if the original and revised rank strings differed, including changes from or to a missing value. |

## Merged records

[merges.csv](data/merges.csv) contains 110 rows. One row per version 7 identifier absorbed into a version 8 visit. The key is `retired_id`.

The 110 retired identifiers refer to 108 retained visits. A separate domestic record removed from the international series has no successor here. This table covers completed merges. Possible links left open appear in `unresolved_link` in visits.csv.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `retired_id` | identifier | Earlier visit identifier retired at consolidation. |
| `visit_id` | identifier | Surviving identifier in visits.csv. |
| `issue` | category | Principal source of duplication, involving office, direction, date or repeated reporting. |
| `assessment` | category | Evidence for combining the records. Five links were judged probable and the others supported. |

## Reference lists

[reference_lists.csv](data/reference_lists.csv) contains 5,333 rows. One row per visit and matched published series. The key is `visit_id` and `list_code`.

The US, UK, Canadian and Italian series count outward travel. The Japanese, Indian and Chinese series allow either direction. A missing visit–series combination means zero matches under these criteria. The [validation notes](docs/validation.md) give the source matching rules and comparison samples.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `visit_id` | identifier | Matched version 8 visit. |
| `list_code` | category | USA for Secretary of Defense travel, GBR for UK travel returns, CAN for travel disclosures, ITA for Diplomatic Outreach, JPN for white papers, IND for annual reports and CHN for the National Defense University database. |
| `n_urls` | count | Distinct addresses for this visit matching this series. |

## Search audits

[audit.csv](data/audit.csv) contains 714 rows. One row per distinct case within an audit round. The key is `case_id`.

The first search audit identified 348 cases and the second 366. Each round used 197 queries, including queries that found no cases. A query can identify several visits. A visit can recur across rounds. Include empty query positions when reproducing query-level resampling. The second comparison uses version 8 retrospectively.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `case_id` | identifier | Audit record key. A denotes the first audit and B the second. |
| `audit_round` | integer | Search audit, 1 or 2. |
| `target_version` | integer | Version used for comparison, 3 for round 1 and 8 for round 2. |
| `query` | integer | Position of the first query to identify the case, numbered 1 to 197 within each round. |
| `kind` | category | Confirmed when the source describes travel as having occurred and announced when only advance notice is available. |
| `first_audit` | flag | 1 if the first audit had already found the second-round case. Blank in the first round. |
| `period` | category | Period of the reported visit, which can differ from the year mentioned in the query. |
| `office_class` | category | Broad audit grouping of defence ministers and military chiefs. |
| `visitor_region` | category | Continent of the visitor, with international organisations grouped separately. |
| `event` | category | Bilateral or multilateral setting assigned during the audit. |
| `visitor_own_sources` | category | Recorded access to the visitor’s own sources. International posts are inapplicable. |
| `page_date_only` | flag | 1 if the page date alone supplied the date for the second-round case. Blank in the first round. |
| `rule_match` | flag | 1 if the initial matching rule identified a candidate in the target version. |
| `matched` | flag | 1 if the case matched after adjudication. |
| `visit_id` | identifier | Matched version 8 visit. Blank for the first audit and unmatched second-round cases. |

## Recoding

[recoding.csv](data/recoding.csv) contains 600 rows. One row per visit sampled from version 3 for independent recoding. The key is `case_id`.

The two sets of comparisons, `r1` and `r2`, use the same sample and measure each reader’s agreement with the earlier coded entry. These records concern a separate exercise from the human check of 100 entries. The [validation notes](docs/validation.md) describe both exercises. Retain only comparable observations in each denominator.

| Field | Type | Definition and missing values |
| --- | --- | --- |
| `case_id` | identifier | Local sample identifier with no direct link to version 8. |
| `grade` | category | Evidence grade in version 3 at the time of sampling. |
| `frame_size` | count | Number of eligible visits in the grade before sampling. This figure repeats for the entire grade. |
| `outcome` | category | Read means the text was available to both readers. Other values indicate an unreachable site, restricted access, missing page, empty text or connection error. |
| `date_basis` | category | Basis of the visit date in version 3. |
| `r1_pair` | flag | 1 if reader 1 agreed with the coded entry on the visiting side and host in the correct direction. Blank if the text could not be read. |
| `r1_office` | flag | 1 if reader 1 agreed with the coded entry on the broad office group. Blank without agreement on the pair. |
| `r1_name` | flag | 1 if reader 1 agreed with the coded entry on the visitor’s name. Blank without a matching pair and two comparable names. |
| `r1_city` | flag | 1 if reader 1 agreed with the coded entry on the city. Blank without a matching pair and two comparable city entries. |
| `r1_event` | flag | 1 if reader 1 agreed with the coded entry on the bilateral or multilateral setting. Blank without a matching pair and two comparable settings. |
| `r1_day_gap` | days | Absolute difference in days between reader 1’s start date and the coded start date. Zero denotes an exact match. Blank without a matching pair and comparable dates. |
| `r1_overlap` | flag | 1 if reader 1’s date interval overlaps the coded interval. Blank without a matching pair and comparable dates. |
| `r2_pair` | flag | 1 if reader 2 agreed with the coded entry on the visiting side and host in the correct direction. Blank if the text could not be read. |
| `r2_office` | flag | 1 if reader 2 agreed with the coded entry on the broad office group. Blank without agreement on the pair. |
| `r2_name` | flag | 1 if reader 2 agreed with the coded entry on the visitor’s name. Blank without a matching pair and two comparable names. |
| `r2_city` | flag | 1 if reader 2 agreed with the coded entry on the city. Blank without a matching pair and two comparable city entries. |
| `r2_event` | flag | 1 if reader 2 agreed with the coded entry on the bilateral or multilateral setting. Blank without a matching pair and two comparable settings. |
| `r2_day_gap` | days | Absolute difference in days between reader 2’s start date and the coded start date. Zero denotes an exact match. Blank without a matching pair and comparable dates. |
| `r2_overlap` | flag | 1 if reader 2’s date interval overlaps the coded interval. Blank without a matching pair and comparable dates. |
