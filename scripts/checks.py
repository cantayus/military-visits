"""Check the public visit data and reproduce the source, office and linkage reviews."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "results"


def read(name):
    return pd.read_csv(DATA / f"{name}.csv", keep_default_na=False, dtype=str)


def require(condition, description):
    if not condition:
        raise ValueError(description)


def index_table(name, key):
    table = read(name).set_index(key)
    require(
        table.index.is_unique and "" not in table.index,
        f"Missing or repeated {key} in {name}",
    )
    return table


def check_visits():
    visits = index_table("visits", "visit_id")
    extra = index_table("visit_variables", "visit_id")
    reports = read("reports")
    collections = index_table("collections", "collection_id")
    domains = index_table("domains", "domain_id")
    addresses = index_table("addresses", "url_id")
    ids = set(visits.index)
    require(
        len(ids) == 22041 and "" not in ids,
        "Unexpected number of visits or empty identifier",
    )
    require(
        set(extra.index) == set(reports.visit_id) == ids, "Unmatched visit identifiers"
    )
    require(not visits.duplicated().any(), "Repeated visit rows after removing the key")
    require(
        (visits.official_iso3 != visits.host_iso3).all(), "Origin equals destination"
    )
    require(
        visits.year.eq(visits.date_start.str[:4]).all(), "Year differs from start date"
    )
    # Year and month values remain strings. Check their ranges without inventing a day.
    for field in ("date_start", "date_end"):
        pd.to_datetime(visits[field], format="ISO8601", errors="raise")
        require(
            visits[field].str.fullmatch(r"\d{4}(?:-\d\d(?:-\d\d)?)?").all(),
            f"Invalid {field}",
        )
        require(
            visits[field].between("2000", "2026-12-22").all(), f"Out of range {field}"
        )
    require(visits.date_start.le(visits.date_end).all(), "End date before start date")
    require(
        len(reports) == 39937
        and not reports.duplicated(["visit_id", "report_number"]).any(),
        "Unexpected report count or repeated report number",
    )
    require(
        set(reports.domain_id) == set(domains.index) and len(domains) == 2108,
        "Domain links",
    )
    require(
        set(reports.url_id) == set(addresses.index) and len(addresses) == 25210,
        "Address links",
    )
    require(
        reports.collection_id.map(collections.stage).eq(reports.stage).all(),
        "Search stage mismatch",
    )
    pairs = set(zip(reports.visit_id, reports.url_id))
    require(
        set(zip(visits.index, visits.primary_url_id)) <= pairs,
        "Primary citation missing from reports",
    )
    grouped = reports.groupby("visit_id")
    for name, expected, observed in [
        ("reports", extra.n_reports, grouped.size()),
        ("URLs", visits.n_sources, grouped.url_id.nunique()),
        ("domains", extra.n_source_domains, grouped.domain_id.nunique()),
        ("collections", extra.n_collections, grouped.collection_id.nunique()),
    ]:
        require(
            expected.astype(int).eq(observed.reindex(expected.index)).all(),
            f"Wrong number of {name} per visit",
        )
    for name in [
        "audit",
        "reference_lists",
        "officer_review",
        "source_review",
        "merges",
    ]:
        require(set(read(name).visit_id) - {""} <= ids, f"Missing keys in {name}")
    available = addresses.index[addresses.public_url.ne("")]
    return visits, {
        "visits": len(visits),
        "reports": len(reports),
        "source_addresses": len(addresses),
        "published_addresses": len(available),
        "visits_with_published_address": reports.loc[
            reports.url_id.isin(available), "visit_id"
        ].nunique(),
        "multiple_addresses": visits.n_sources.astype(int).gt(1).sum(),
        "multiple_domains": extra.n_source_domains.astype(int).gt(1).sum(),
        "day_precision": visits.date_precision.eq("day").sum(),
        "day_precision_explicit": (
            visits.date_precision.eq("day")
            & visits.date_basis.isin(["visit_date", "visit_date_in_text"])
        ).sum(),
    }


def reviews(visits):
    src = index_table("source_review", "review_id").drop(columns="visit_id").astype(int)
    mismatch = src.v6_n_sources.ne(src.v6_distinct_report_urls)
    require(mismatch.eq(src.v6_count_mismatch).all(), "Initial discrepancies")
    require(
        src.v6_distinct_report_urls.add(src.reports_added)
        .eq(src.revised_n_sources)
        .all(),
        "Counts after restoring citations",
    )
    restored = src.reports_added.gt(0)
    recount = src.loc[mismatch & ~restored]
    office = index_table("officer_review", "review_id")
    joined = index_table("merges", "retired_id")
    require(
        not joined.index.isin(visits.index).any(), "Retired identifiers in visit data"
    )
    require(
        set(joined.loc[joined.assessment.eq("probable"), "visit_id"])
        == set(visits.index[visits.probable_match.eq("1")]),
        "Probable matches differ",
    )
    possible = set()
    for key, links in visits.unresolved_link.items():
        if links:
            for other in links.split("|"):
                require(
                    other in visits.index and key != other, "Invalid unresolved link"
                )
                possible.add(tuple(sorted([key, other])))
    return {
        "source_rows_reviewed": len(src),
        "v6_source_discrepancies": mismatch.sum(),
        "visits_with_restored_reports": restored.sum(),
        "restored_reports": src.reports_added.sum(),
        "recount_increased": recount.revised_n_sources.gt(recount.v6_n_sources).sum(),
        "recount_decreased": recount.revised_n_sources.lt(recount.v6_n_sources).sum(),
        "officer_rows_reviewed": len(office),
        "initial_other_four_star": office.original_category.eq("other_four_star").sum(),
        "retained_ranks_changed": office.loc[
            office.decision.eq("retained"), "rank_changed"
        ]
        .astype(int)
        .sum(),
        "officers_outside_scope": office.decision.eq("excluded").sum(),
        "deputy_or_vice_office": office.basis.eq("deputy or vice office").sum(),
        "officers_restored": office.decision.eq("restored").sum(),
        "v7_entries_combined": len(joined),
        "v8_visits_affected": joined.visit_id.nunique(),
        "probable_matches": joined.assessment.eq("probable").sum(),
        "unresolved_visits": visits.unresolved_link.ne("").sum(),
        "unresolved_pairs": len(possible),
    }


def main():
    visits, counts = check_visits()
    counts.update(reviews(visits))
    OUT.mkdir(exist_ok=True)
    pd.Series(counts, name="count").rename_axis("measure").to_csv(OUT / "checks.csv")
    print(f"Verified {len(visits):,} visits and {counts['reports']:,} report links.")


if __name__ == "__main__":
    main()
