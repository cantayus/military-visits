"""Validation tables for the military visits data. Run from the repository root."""

import argparse
from math import sqrt
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
N_QUERIES = 197
GROUPS = {
    "USA": "US Secretary of Defense travel list",
    "GBR": "UK travel returns",
    "CAN": "Canadian travel disclosures",
    "JPN": "Japanese white papers",
    "IND": "Indian annual reports",
    "CHN": "NDU China database",
    "ITA": "Diplomatic Outreach data, Italy",
}


def read(folder, stem):
    return pd.read_csv(folder / f"{stem}.csv", dtype=str, keep_default_na=False)


def save(table, folder, stem):
    table.to_csv(folder / f"{stem}.csv", index=False, lineterminator="\n")


def agreement(matches, total):
    """Return percentages and a two-sided 95% Wilson interval."""
    p = matches / total
    z = 1.96
    scale = 1 + z**2 / total
    middle = (p + z**2 / (2 * total)) / scale
    half = z * sqrt(p * (1 - p) / total + z**2 / (4 * total**2)) / scale
    return {
        "k": matches,
        "n": total,
        "pct": 100 * p,
        "lo": max(0, 100 * (middle - half)),
        "hi": min(100, 100 * (middle + half)),
    }


def recoding(sample, output):
    """Figure 7 and Table S4 use the historical random sample from version 3."""
    outcomes = pd.crosstab(sample.outcome, sample.grade, margins=True)
    save(outcomes.reset_index(), output, "recoding_funnel")
    rows = []
    for reader in (1, 2):
        fields = sample.filter(regex=f"^r{reader}_").apply(
            pd.to_numeric, errors="coerce"
        )
        fields.columns = fields.columns.str[3:]
        gap = fields.day_gap
        comparisons = {
            "pair": fields.pair,
            "grade_A": fields.pair[sample.grade == "A"],
            "grade_B": fields.pair[sample.grade == "B"],
            "office": fields.office,
            "name": fields.name,
            "city": fields.city,
            "event": fields.event,
            "day_exact": gap.dropna().eq(0),
            "day_within_one": gap.dropna().le(1),
            "overlap": fields.overlap,
        }
        for label, values in comparisons.items():
            rows.append(
                dict(
                    reader=reader,
                    field=label,
                    **agreement(int(values.sum()), int(values.count())),
                )
            )
    save(pd.DataFrame(rows), output, "recoding_agreement")


def list_overlap(visits, links, output):
    """Published lists and other sources, in both directions (Figure 8, Tables S5a and S5b)."""
    visits = visits[
        visits.year.between(2010, 2025) & visits.event_type.eq("bilateral_visit")
    ]
    counts = links.pivot(index="visit_id", columns="list_code", values="n_urls")
    rows = []
    for iso, label in GROUPS.items():
        directions = {"official_iso3": ""}
        if iso in {"JPN", "IND", "CHN"}:
            directions = {
                "official_iso3": ", visits made",
                "host_iso3": ", visits received",
            }
        hits = visits.visit_id.map(counts[iso]).fillna("0").astype(int)
        listed = hits.gt(0)
        elsewhere = hits.lt(visits.n_sources)
        for side, suffix in directions.items():
            for role, minister in (("ministers", True), ("chiefs", False)):
                base = visits[side].eq(iso) & visits.category.eq("defence_minister").eq(
                    minister
                )
                annual = visits.loc[base & listed, "year"].value_counts()
                eligible = annual[annual >= 3].index
                samples = {
                    "listed": base & listed,
                    "elsewhere": base & elsewhere & visits.year.isin(eligible),
                }
                for direction, mask in samples.items():
                    total = int(mask.sum())
                    if total < 30:
                        continue
                    years = "2010-2025"
                    if direction == "elsewhere":
                        years = f"{eligible.min()}-{eligible.max()}"
                    matches = int((mask & listed & elsewhere).sum())
                    rows.append(
                        dict(
                            direction=direction,
                            series=label + suffix,
                            office=role,
                            years=years,
                            **agreement(matches, total),
                        )
                    )
    result = pd.DataFrame(rows)
    save(result, output, "list_overlap")
    return result


def publisher_flags(visits, reports, include_databases):
    """One indicator per side, with one row per visit irrespective of the number of reports."""
    sources = reports.loc[reports.source_country.ne("")]
    if not include_databases:
        sources = sources.loc[sources.source_type.ne("research_database")]
    pairs = sources[["visit_id", "source_country"]].drop_duplicates()
    keys = pd.MultiIndex.from_frame(pairs)
    data = visits.copy()
    data["visitor"] = pd.MultiIndex.from_frame(data[["visit_id", "origin"]]).isin(keys)
    data["host"] = pd.MultiIndex.from_frame(data[["visit_id", "host_iso3"]]).isin(keys)
    data["both"] = data.visitor & data.host
    data["known"] = data.visit_id.isin(pairs.visit_id)
    return data


def publisher_summary(data, included):
    outside = data.known & ~data.visitor
    return {
        "database_included": int(included),
        "visits": len(data),
        "visitor_only": int((data.visitor & ~data.host).sum()),
        "host_only": int((data.host & ~data.visitor).sum()),
        "both": int(data.both.sum()),
        "third_party_only": int((outside & ~data.host).sum()),
        "unidentified": int((~data.known).sum()),
        "outside_only": int(outside.sum()),
        "outside_only_pct": 100 * outside.mean(),
    }


def capture_sample(data):
    """Retain countries whose own sources report at least 20 visits in each role."""
    sample = data[
        data.year.between(2013, 2025)
        & data.grade.isin(["A", "B"])
        & data.event_type.eq("bilateral_visit")
        & data.origin.ne(data.host_iso3)
    ]
    departures = sample.loc[sample.visitor, "origin"].value_counts()
    arrivals = sample.loc[sample.host, "host_iso3"].value_counts()
    valid = departures[departures >= 20].index.intersection(
        arrivals[arrivals >= 20].index
    )
    return sample[sample.origin.isin(valid) & sample.host_iso3.isin(valid)], valid


def chapman(visitor, host, both):
    return (visitor + 1) * (host + 1) / (both + 1) - 1


def coverage(group):
    """Resample ordered country pairs, retaining all of each pair's observations."""
    pairs = group.groupby(["origin", "host_iso3"], sort=True)[
        ["visitor", "host", "both"]
    ]
    counts = pairs.sum().to_numpy(dtype=np.int64)
    visitor, host, both = map(int, counts.sum(axis=0))
    estimate = chapman(visitor, host, both)
    either = visitor + host - both
    rng = np.random.default_rng(1)
    draws = rng.integers(0, len(counts), size=(2000, len(counts)))
    # Summing each column separately limits memory use for the bootstrap.
    a, b, c = (column[draws].sum(axis=1) for column in counts.T)
    shares = 100 * (a + b - c) / chapman(a, b, c)
    lo, hi = np.percentile(shares, [2.5, 97.5])
    return {
        "visits": len(group),
        "visitor": visitor,
        "host": host,
        "both": both,
        "either": either,
        "estimated_total": round(estimate),
        "estimated_neither": round(estimate - either),
        "pct": 100 * either / estimate,
        "lo": lo,
        "hi": hi,
    }


def publisher_overlap(visits, reports, output):
    """Compare publisher origins and calculate Figure 9 under two attribution rules."""
    summary, estimates, origins = [], [], []
    for included in (False, True):
        data = publisher_flags(visits, reports, included)
        summary.append(publisher_summary(data, included))
        sample, countries = capture_sample(data)
        groups = {
            "all": sample,
            "ministers": sample[sample.category == "defence_minister"],
            "chiefs": sample[sample.category != "defence_minister"],
            "2013-2016": sample[sample.year <= 2016],
            "2017-2020": sample[sample.year.between(2017, 2020)],
            "2021-2025": sample[sample.year >= 2021],
        }
        for name, group in groups.items():
            estimates.append(
                dict(
                    database_included=int(included),
                    group=name,
                    countries=len(countries),
                    **coverage(group),
                )
            )
        if included:
            reporting_by_year(data, reports, output)
        else:
            for origin, group in sample[sample.host].groupby("origin"):
                if len(group) >= 25:
                    origins.append(
                        dict(
                            official_iso3=origin,
                            official_country=group.official_country.iat[0],
                            **agreement(int(group.visitor.sum()), len(group)),
                        )
                    )
    save(pd.DataFrame(summary), output, "publisher_origins")
    save(pd.DataFrame(estimates), output, "capture")
    save(pd.DataFrame(origins).sort_values("pct"), output, "capture_by_origin")
    return summary, estimates


def reporting_by_year(data, reports, output):
    """Figure 10 counts domestic coverage in at least 22 of the 24 years from 2002 to 2025."""
    # The original annual series compared publisher codes with the literal
    # country or organisation label whenever a visitor lacked an ISO code.
    identity = data[["visit_id", "year", "host_iso3"]].copy()
    identity["sender"] = data.official_iso3.where(
        data.official_iso3.ne(""), data.official_country
    )
    sources = (
        reports[["visit_id", "source_country"]]
        .drop_duplicates()
        .merge(identity, on="visit_id", validate="m:1")
    )
    same_side = sources.source_country.eq(sources.sender) | sources.source_country.eq(
        sources.host_iso3
    )
    domestic = sources.loc[same_side].rename(columns={"source_country": "country"})
    observed = (
        domestic[domestic.year.between(2002, 2025)].groupby("country").year.nunique()
    )
    stable = observed[observed >= 22].index
    annual = data.groupby("year").size().to_frame("visits")
    subset = domestic[domestic.country.isin(stable)]
    annual["long_running_visits"] = subset.groupby("year").visit_id.nunique()
    annual["reporting_countries"] = domestic.groupby("year").country.nunique()
    for name, indicator in (
        ("day", data.date_precision.eq("day")),
        ("named", data.named.eq("yes")),
        ("multiple_urls", data.n_sources.gt(1)),
    ):
        annual[name + "_pct"] = 100 * indicator.groupby(data.year).mean()
    save(annual.fillna(0).reset_index(), output, "reporting_by_year")
    save(
        observed.loc[stable].rename("years").reset_index(),
        output,
        "long_running_countries",
    )


def date_checks(visits, reports, output):
    """Compare dates across domains and measure delays from visit to publication."""
    day = reports[reports.record_date_precision.eq("day")]
    dated = day[day.record_date_kind == "visit date in a table or report"]
    spans = dated.groupby("visit_id").agg(
        domains=("domain_id", "nunique"),
        start=("record_date", "min"),
        end=("record_date", "max"),
    )
    spans = spans[spans.domains >= 2]
    differences = (pd.to_datetime(spans.end) - pd.to_datetime(spans.start)).dt.days
    publications = day[day.record_date_kind == "publication date"]
    visits = visits[
        visits.date_precision.eq("day") & visits.date_basis.eq("visit_date")
    ]
    linked = publications.merge(
        visits[["visit_id", "date_start"]], on="visit_id", validate="m:1"
    )
    lag = (
        pd.to_datetime(linked.record_date) - pd.to_datetime(linked.date_start)
    ).dt.days
    window = lag[lag.between(-10, 15)]
    series = (
        window.value_counts().reindex(range(-10, 16), fill_value=0).rename("reports")
    )
    counts = series.rename_axis("days").to_frame()
    counts["cumulative_pct"] = 100 * series.cumsum() / len(window)
    save(counts.reset_index(), output, "publication_lags")
    summary = {
        "visits_multiple_domains": len(spans),
        "same_day_pct": 100 * differences.eq(0).mean(),
        "within_one_day_pct": 100 * differences.le(1).mean(),
        "within_three_days_pct": 100 * differences.le(3).mean(),
        "dated_publications": len(lag),
        "in_window": len(window),
        "publication_before_pct": 100 * window.lt(0).mean(),
        "publication_day_0_to_1_pct": 100 * window.between(0, 1).mean(),
        "publication_day_0_to_3_pct": 100 * window.between(0, 3).mean(),
    }
    save(pd.DataFrame([summary]), output, "date_checks")


def audit_summary(audit, output):
    """Bootstrap the 197 query positions, including queries with no qualifying visits."""
    rng = np.random.default_rng(20261224)
    draws = rng.integers(0, N_QUERIES, size=(5000, N_QUERIES))
    rows = []

    def add(table, variable, label, frame, match="matched"):
        pos = frame["query"].astype(int).to_numpy() - 1
        if len(pos) == 0 or pos.min() < 0 or pos.max() >= N_QUERIES:
            raise ValueError("Unexpected audit query positions.")
        totals = np.bincount(pos, minlength=N_QUERIES)
        misses = np.bincount(pos[frame[match].eq("0").to_numpy()], minlength=N_QUERIES)
        n = totals[draws].sum(axis=1)
        m = misses[draws].sum(axis=1)
        valid = n > 0
        lo, hi = np.percentile(100 * m[valid] / n[valid], [2.5, 97.5])
        rows.append(
            {
                "table": table,
                "variable": variable,
                "group": label,
                "found": len(frame),
                "matched": len(frame) - misses.sum(),
                "missing": misses.sum(),
                "missing_pct": 100 * misses.sum() / len(frame),
                "lo": lo,
                "hi": hi,
            }
        )

    for stage, table in (("1", "S6"), ("2", "9")):
        candidates = audit[(audit.audit_round == stage) & (audit.first_audit != "1")]
        sample = candidates[candidates.kind == "confirmed"]
        add(table, "all", "all", sample)
        fields = ["period", "office_class", "visitor_region", "event"]
        if stage == "2":
            fields.append("visitor_own_sources")
        for variable in fields:
            for label, group in sample.groupby(variable):
                add(table, variable, label, group)
        if stage == "2":
            add("sensitivity", "comparison", "rule only", sample, "rule_match")
            add("sensitivity", "comparison", "include announcements", candidates)
            add(
                "sensitivity",
                "comparison",
                "exclude page dates",
                sample[sample.page_date_only == "0"],
            )
    result = pd.DataFrame(rows)
    save(result, output, "audit_summary")
    return result


def main(data, output):
    output.mkdir(parents=True, exist_ok=True)
    visits = read(data, "visits")
    reports = read(data, "reports")
    links = read(data, "reference_lists")
    audit = read(data, "audit")
    if not visits.visit_id.is_unique or set(reports.visit_id) != set(visits.visit_id):
        raise ValueError("The visit and report identifiers do not match.")
    if not links.visit_id.isin(visits.visit_id).all():
        raise ValueError("A reference record has no corresponding visit.")
    second = audit[audit.audit_round == "2"]
    if not second.visit_id.isin(visits.visit_id).equals(second.matched.eq("1")):
        raise ValueError("The second audit uses a different visit file.")
    visits["year"] = visits.year.astype(int)
    visits["n_sources"] = visits.n_sources.astype(int)
    visits["origin"] = visits.official_iso3.where(
        visits.official_iso3.ne(""),
        visits.official_country.replace({"European Union": "EU"}),
    )
    recoding(read(data, "recoding"), output)
    lists = list_overlap(visits, links, output)
    origins, estimates = publisher_overlap(visits, reports, output)
    date_checks(visits, reports, output)
    results = audit_summary(audit, output)
    print(
        f"Visits with an identified outside publisher only  {origins[1]['outside_only_pct']:.1f}%"
    )
    main_estimate = estimates[0]
    print(
        f"Estimated coverage by either country  {main_estimate['pct']:.1f}% "
        f"({main_estimate['lo']:.1f}–{main_estimate['hi']:.1f}%)"
    )
    for direction, group in lists.groupby("direction"):
        print(f"Median overlap, {direction}  {group.pct.median():.1f}%")
    for row in results[results.variable == "all"].itertuples():
        print(
            f"Table {row.table}  {row.matched} of {row.found} found in the dataset, "
            f"{row.missing_pct:.1f}% missing ({row.lo:.1f}–{row.hi:.1f}%)"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--output", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    main(args.data, args.output)
