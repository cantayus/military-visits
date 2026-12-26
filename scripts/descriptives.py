"""Descriptive tables in the Military Visits data paper, manuscript version 12."""

import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

OFFICES = [
    ("defence_minister", "DM", "Defence minister"),
    ("chief_of_defence", "CD", "Chief of defence"),
    ("army_chief", "AR", "Army chief"),
    ("navy_chief", "NV", "Navy chief"),
    ("air_chief", "AF", "Air force chief"),
    ("other_four_star", "FS", "Other four-star officer"),
]
ARCHIVES = [
    "japan_white_papers",
    "japan_ministry",
    "uk_travel",
    "canada_travel",
    "us_travel",
    "china_diplomacy",
    "india_press",
    "diplomatic_outreach",
    "news_index",
    "annual_reports",
    "nato",
    "other_archives",
]
SELECTED = [
    "USA",
    "CHN",
    "FRA",
    "AUS",
    "PAK",
    "TUR",
    "RUS",
    "THA",
    "KOR",
    "VNM",
    "ISR",
    "NZL",
    "PHL",
    "GRC",
    "SAU",
    "EGY",
    "IRN",
    "ARE",
    "IRQ",
]


def collection_tables(reports, intake, collections):
    # The first entry in the collection order receives credit for a new visit.
    links = reports[["visit_id", "stage", "collection_id"]].drop_duplicates()
    first = links.sort_values("collection_id").drop_duplicates("visit_id")
    stages = links.drop_duplicates(["visit_id", "stage"])
    exclusive = stages[~stages.visit_id.duplicated(keep=False)]

    table = intake.set_index("stage").astype(int)
    t3 = pd.DataFrame(
        {"records_collected": table.sum(axis=1), "eligible_records": table.eligible}
    )
    t3["visits_covered"] = stages.stage.value_counts()
    t3["new_visits"] = first.stage.value_counts()
    t3["unique_to_stage"] = exclusive.stage.value_counts()
    t3.loc["All"] = t3.sum()
    t3.loc["All", "visits_covered"] = stages.visit_id.nunique()

    s2 = (
        collections[collections.stage.str.startswith("round_")]
        .set_index("collection_id")
        .copy()
    )
    years = s2.years_covered.str.removeprefix("dates of the records coded: ")
    s2["years_covered"] = years.str.replace(r"^(\d{4}) to \1$", r"\1", regex=True)
    s2["records_coded"] = s2.pop("records_coded").astype(int)
    s2["visits_supported"] = links.collection_id.value_counts()
    s2["new_visits"] = first.collection_id.value_counts().reindex(
        s2.index, fill_value=0
    )
    totals = s2.groupby("stage")[
        ["records_coded", "visits_supported", "new_visits"]
    ].sum()
    totals["entries"] = s2.groupby("stage").size()
    return t3.reset_index(), s2.reset_index(), totals.reset_index()


def archives(visits, reports):
    # Non-archive reports have a blank group and preclude exclusivity.
    only = reports.groupby("visit_id").archive_group.transform("nunique").eq(1)
    a = reports[reports.stage.eq("archive")].copy()
    a["year"] = a.visit_id.map(visits.set_index("visit_id").year)
    a["exclusive"] = a.visit_id.where(only)
    return (
        a.groupby("archive_group")
        .agg(
            first_year=("year", "min"),
            last_year=("year", "max"),
            visits_supported=("visit_id", "nunique"),
            exclusive_visits=("exclusive", "nunique"),
        )
        .loc[ARCHIVES]
        .reset_index()
    )


def fields(visits):
    indicators = {
        "host_counterpart": "counterpart_recorded",
        "purpose": "purpose_recorded",
        "evidence_text": "excerpt_recorded",
        "locator": "locator_recorded",
        "notes": "notes_recorded",
    }
    partial = [
        "official_iso3",
        "official_name",
        "name_basis",
        "rank",
        "host_city",
        "host_counterpart",
        "purpose",
        "evidence_text",
        "locator",
        "unresolved_link",
        "notes",
    ]
    rows = []
    for field in partial:
        key = indicators.get(field, field)
        n = (
            visits[key].eq("1").sum()
            if field in indicators
            else visits[key].ne("").sum()
        )
        pct = 100 * n / len(visits)
        published = round(pct, 1) if field == "unresolved_link" else round(pct)
        rows.append((field, key, n, len(visits) - n, round(pct, 3), published))
    columns = [
        "field",
        "public_field",
        "recorded",
        "blank",
        "percent",
        "published_percent",
    ]
    return pd.DataFrame(rows, columns=columns)


def partners(v):
    d = v[v.year.between("2013", "2026")]
    names = dict(zip(d.origin, d.official_country))
    names.update(zip(d.host_iso3, d.host_country))
    rows = []
    for state in ["USA", "CHN", "RUS", "GBR", "FRA", "TUR"]:
        made = d[d.origin.eq(state)]
        received = d[d.host_iso3.eq(state)]
        ties = (
            pd.DataFrame(
                {
                    "made": made.groupby("host_iso3").size(),
                    "received": received.groupby("origin").size(),
                }
            )
            .fillna(0)
            .astype(int)
        )
        ties["total"] = ties.made + ties.received
        ties = ties.sort_values(["total", "made"], ascending=False, kind="stable")

        def top(direction, ties=ties):
            ranked = ties[direction].sort_values(ascending=False, kind="stable").head(5)
            return ", ".join(f"{names[code]} {n}" for code, n in ranked.items())

        share = 100 * made.source_side.isin(["visitor", "both"]).mean()
        rows.append(
            (
                state,
                names[state],
                len(made),
                made.host_iso3.nunique(),
                len(received),
                received.origin.nunique(),
                len(ties),
                (ties[["made", "received"]] > 0).all(axis=1).sum(),
                round(share, 1) if share < 1 else round(share),
                top("made"),
                top("received"),
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "iso3",
            "state",
            "visits_made",
            "hosts",
            "visits_received",
            "origins",
            "partners",
            "both_ways",
            "domestic_share_pct",
            "leading_destinations",
            "leading_origins",
        ],
    )


def country_log(v, r, log, domains):
    official_types = [
        "defence_ministry",
        "military_hq",
        "armed_force",
        "government",
        "government_open_data",
        "official_news_agency",
        "embassy",
    ]
    domain = r.domain_id.map(domains.set_index("domain_id").domain)
    # The country log excludes specific copies of national publications on third-party sites.
    mirrors = domain.isin(
        ["militarydoctrines.com", "files.pca-cpa.org", "nuke.fas.org", "media.nti.org"]
    )
    mirror_origins = r.source_country.isin(["CHN", "KOR", "UKR", "PAK", "LVA"])
    own = r[r.source_type.isin(official_types) & ~(mirrors & mirror_origins)].copy()
    own["year"] = own.record_date.str[:4].replace("", pd.NA)
    same = own.source_country == own.visit_id.map(v.set_index("visit_id").origin)
    groups = own.groupby("source_country")
    key = log.iso3.where(log.iso3 != "", log.country)
    out = log[["iso3", "country", "reading_status"]].copy()
    out["first_year"] = key.map(groups.year.min()).fillna("")
    out["last_year"] = key.map(groups.year.max()).fillna("")
    counts = {
        "visits_from_own_sites": groups.visit_id.nunique(),
        "visits_by_its_officials": v.origin.value_counts(),
        "visits_hosted": v.host_iso3.value_counts(),
        "visits_by_its_officials_from_own_sites": own[same]
        .groupby("source_country")
        .visit_id.nunique(),
    }
    for field, values in counts.items():
        out[field] = key.map(values).fillna(0).astype(int)
    return out


def access(log):
    jurisdictions = log[~log.iso3.isin(["", "PYF", "GUM", "NCL", "TCA"])]
    labels = {
        "news or release archive read": "News or release archive read",
        "read in part": "Own pages read in part",
        "single pages only": "Own pages read in part",
        "refused automated reading": "Refused automated reading",
        "no answer": "No answer, or nothing usable",
        "opened, nothing usable": "No answer, or nothing usable",
        "no own source recorded": "No source of its own recorded",
    }
    counts = jurisdictions.reading_status.map(labels).value_counts()
    return (
        counts.loc[list(dict.fromkeys(labels.values()))]
        .rename_axis("access")
        .reset_index(name="jurisdictions")
    )


def queries(rounds):
    s3 = rounds.set_index("round")[
        ["queries", "result_listings", "distinct_urls", "first"]
    ].astype(int)
    s3.loc["All"] = s3.sum()
    s3["visits_per_100_queries"] = (100 * s3["first"] / s3.queries).round().astype(int)
    return s3.rename(columns={"first": "visits"}).reset_index()


def main(data, output):
    def read(stem):
        return pd.read_csv(data / f"{stem}.csv", dtype=str, keep_default_na=False)

    def save(stem, frame):
        frame.to_csv(output / f"{stem}.csv", index=False, lineterminator="\n")

    output.mkdir(parents=True, exist_ok=True)
    v, x, r = read("visits"), read("visit_variables"), read("reports")
    v = v.merge(
        x[["visit_id", "source_side"]], on="visit_id", how="left", validate="1:1"
    )
    if v.source_side.isna().any() or set(v.visit_id) != set(r.visit_id):
        raise ValueError("Visit identifiers differ across the three event files.")
    v["origin"] = v.official_iso3.where(v.official_iso3 != "", v.official_country)
    t1 = pd.DataFrame(OFFICES, columns=["category", "code", "office"])
    t1["visits"] = t1.category.map(v.category.value_counts())
    save("table_01", t1)
    save("offices_by_year", pd.crosstab(v.year, v.category)[t1.category].reset_index())

    intake = read("intake")
    t3, s2, totals = collection_tables(r, intake, read("collections"))
    save("table_03", t3)
    save("table_04", archives(v, r))
    save("table_s2", s2)
    save("table_s2_totals", totals)
    rounds = read("search_rounds")
    s3 = queries(rounds)
    save("table_s3", s3)
    search = read("search_totals").astype(int).iloc[0]
    focused = rounds["round"].eq("Focused")
    if rounds.result_listings.astype(int).sum() != search.result_listings:
        raise ValueError("Round totals differ from the logged result count.")
    search_counts = {
        "Initial queries": rounds.loc[~focused, "queries"].astype(int).sum(),
        "Follow-up queries": rounds.loc[focused, "queries"].astype(int).sum(),
        "Result listings": search.result_listings,
        "Targeted regional queries": search.regional_queries,
        "Supplementary rounds": len(totals),
        "Supplementary sources or groups": len(s2),
    }
    save("table_02", pd.DataFrame(search_counts.items(), columns=["item", "count"]))

    log = read("coverage")
    s1 = country_log(v, r, log, read("domains"))
    if not s1.astype(str).equals(log.astype(str)):
        raise ValueError(
            "Recomputed years or visit counts differ from the country log."
        )
    save("table_s1", s1)
    save("jurisdiction_access", access(s1))
    t5 = s1.set_index("iso3").loc[
        SELECTED, ["country", "visits_by_its_officials", "visits_hosted"]
    ]
    t5.columns = ["country", "outbound", "inbound"]
    save("table_05", t5.reset_index())

    linked = intake[["eligible", "other_officers", "before_2000"]].astype(int)
    materials = {
        "Visits in the main dataset": len(v),
        "Visits with derived variables": len(x),
        "Reports": len(r),
        "Original records linked to visits": linked.sum().sum(),
        "Country log entries": len(s1),
        "Supplementary search rounds": len(totals),
        "Excluded records": intake.excluded.astype(int).sum(),
        "Source records reviewed": read("source_review").review_id.nunique(),
        "Officer decisions": read("officer_review").review_id.nunique(),
        "Duplicate entries merged": read("merges").retired_id.nunique(),
        "Visits sampled for recoding": read("recoding").case_id.nunique(),
    }
    save("table_06", pd.DataFrame(materials.items(), columns=["material", "count"]))
    save("table_07", fields(v))
    save("table_10", partners(v))
    print(f"Descriptive tables written to {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--output", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    main(args.data, args.output)
