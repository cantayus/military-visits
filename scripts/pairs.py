"""Reproduce the country comparisons in Figures 14–15 and Tables 11, 12 and S8."""

import argparse
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
YEARS = range(2013, 2026)
TREATY_YEARS = range(2013, 2019)


def read_visits(folder):
    primary = [
        "visit_id",
        "year",
        "official_iso3",
        "host_iso3",
        "official_country",
        "host_country",
        "category",
        "event_type",
        "grade",
        "counterpart_recorded",
    ]
    derived = ["visit_id", "multilateral", "sender_cow_code", "host_cow_code"]
    options = {"dtype": str, "keep_default_na": False}
    visits = pd.read_csv(folder / "visits.csv", usecols=primary, **options)
    variables = pd.read_csv(folder / "visit_variables.csv", usecols=derived, **options)
    if set(visits.visit_id) != set(variables.visit_id):
        raise ValueError("The two input files must cover the same visits.")
    data = visits.merge(variables, on="visit_id", validate="one_to_one")
    data = data.rename(columns={"official_iso3": "origin", "host_iso3": "destination"})
    data["year"] = data.year.astype(int)
    data = data.loc[
        data.year.isin(YEARS) & data.origin.ne("") & data.destination.ne("")
    ].copy()
    if data.origin.eq(data.destination).any():
        raise ValueError("A country cannot be its own destination.")
    if not data.grade.isin(["A", "B", "C"]).all():
        raise ValueError("Unrecognised evidence grade.")
    if not data[["counterpart_recorded", "multilateral"]].isin(["0", "1"]).all().all():
        raise ValueError("Expected binary counterpart and multilateral indicators.")
    # Sort each pair by code and preserve the actual direction in two indicators.
    forward = data.origin.lt(data.destination)
    data["a"] = data.origin.where(forward, data.destination)
    data["b"] = data.destination.where(forward, data.origin)
    data["outbound"] = forward.astype(int)
    data["inbound"] = (~forward).astype(int)
    data["minister"] = data.category.eq("defence_minister")
    data["grade_c"] = data.grade.eq("C")
    data["bilateral"] = data.event_type.eq("bilateral_visit") & data.multilateral.eq(
        "0"
    )
    return data


def country_table(data):
    columns = ["iso", "name", "cow"]
    origins = data[["origin", "official_country", "sender_cow_code"]].set_axis(
        columns, axis=1
    )
    hosts = data[["destination", "host_country", "host_cow_code"]].set_axis(
        columns, axis=1
    )
    countries = pd.concat([origins, hosts]).drop_duplicates()
    if not countries.iso.is_unique:
        raise ValueError("Country names and numerical codes must agree across roles.")
    return countries.set_index("iso").sort_index()


def annual_coverage(visits, years):
    """Partners outside the eventual sample count when establishing coverage."""
    sample = visits[visits.year.isin(years)]
    sent = sample.groupby("origin").year.nunique()
    received = sample.groupby("destination").year.nunique()
    return sent[sent == len(years)].index.intersection(
        received[received == len(years)].index
    )


def pair_counts(data, countries):
    """Include country pairs with no observed visits in the denominator."""
    universe = pd.MultiIndex.from_tuples(
        combinations(sorted(countries), 2), names=["a", "b"]
    )
    counts = data.groupby(["a", "b"]).agg(
        outbound=("outbound", "sum"),
        inbound=("inbound", "sum"),
        years=("year", "nunique"),
        ministers=("minister", "sum"),
        grade_c=("grade_c", "sum"),
    )
    annual = data.groupby(["a", "b", "year"]).origin.nunique()
    counts["two_way_years"] = annual.eq(2).groupby(level=["a", "b"]).sum()
    counts = counts.reindex(universe, fill_value=0)
    counts["visits"] = counts.outbound + counts.inbound
    counts["directions"] = counts[["outbound", "inbound"]].gt(0).sum(axis=1)
    return counts


def with_names(table, names):
    return table.assign(
        country_a=table.index.get_level_values("a").map(names),
        country_b=table.index.get_level_values("b").map(names),
    )


def visit_outputs(data, visits, countries, out):
    names = countries.name.to_dict()
    long_group = annual_coverage(visits, YEARS)
    short_group = annual_coverage(visits, TREATY_YEARS)
    countries["annual_2013_2018"] = countries.index.isin(short_group).astype(int)
    countries["annual_2013_2025"] = countries.index.isin(long_group).astype(int)
    countries.to_csv(out / "country_coverage.csv")

    by_year = (
        data.assign(
            minister_visit=data.minister & data.bilateral,
            c_visit=data.grade_c & data.bilateral,
        )
        .groupby(["origin", "destination", "year"])
        .agg(
            bilateral=("bilateral", "sum"),
            all_events=("visit_id", "size"),
            ministers=("minister_visit", "sum"),
            grade_c=("c_visit", "sum"),
        )
    )
    by_year.to_csv(out / "directed_years.csv")
    pairs = with_names(pair_counts(visits, names), names)
    covered = pairs.index.isin(
        pd.MultiIndex.from_tuples(combinations(sorted(long_group), 2))
    )
    pairs["annual_coverage"] = covered.astype(int)
    pairs.to_csv(out / "pairs_2013_2025.csv")

    routes = pairs.sort_values("visits", ascending=False, kind="stable").head(12)
    links = []
    for (a, b), row in routes.iterrows():
        for source, target in [(a, b), (b, a)]:
            series = [by_year.bilateral.get((source, target, y), 0) for y in YEARS]
            links.append([source, target, *series, sum(series), row.two_way_years])
    columns = ["origin", "destination", *YEARS, "visits", "two_way_years"]
    routes = pd.DataFrame(links, columns=columns)
    routes.to_csv(out / "figure_14_routes.csv", index=False)

    order = sorted(long_group, key=lambda iso: names[iso].casefold())
    matrix = visits.groupby(["origin", "destination"]).size().unstack(fill_value=0)
    matrix = matrix.reindex(index=order, columns=order, fill_value=0)
    matrix.to_csv(out / "figure_15_matrix.csv")
    if (
        pairs.visits.sum() != len(visits)
        or matrix.to_numpy().sum() != pairs[covered].visits.sum()
    ):
        raise ValueError(
            "The directional counts do not reconcile with the pair totals."
        )
    print(
        f"{len(visits):,} bilateral visits across {pairs.visits.gt(0).sum():,} observed pairs."
    )
    print(
        f"Figure 15 covers {len(order)} countries and {matrix.to_numpy().sum():,} visits."
    )
    return short_group, routes, matrix


def treaty_years(path, countries, pairs):
    """Read the two ATOP 5.1 dyad-year files directly from the CSV archive."""
    if countries.cow.eq("").any() or countries.cow.duplicated().any():
        raise ValueError("The treaty sample needs distinct numerical country codes.")
    codes = dict(zip(countries.cow.astype(int), countries.index))

    def extract(archive, filename, first, second):
        matches = [p for p in archive.namelist() if Path(p).name == filename]
        if len(matches) != 1:
            raise ValueError(f"Expected one {filename} in the ATOP 5.1 CSV archive.")
        with archive.open(matches[0]) as stream:
            frame = pd.read_csv(stream, usecols=[first, second, "year", "defense"])
        frame = frame[frame.year.isin(TREATY_YEARS)]
        if set(codes).difference(set(frame[first]) | set(frame[second])):
            raise ValueError("Missing treaty sample countries in " + filename)
        frame = frame[frame[first].isin(codes) & frame[second].isin(codes)].copy()
        frame["a"] = frame[first].map(codes)
        frame["b"] = frame[second].map(codes)
        return frame

    with ZipFile(path) as archive:
        shared = extract(archive, "atop5_1dy.csv", "mem1", "mem2")
        directed = extract(archive, "atop5_1ddyr.csv", "stateA", "stateB")

    # ATOP lists shared agreements. Absent pair-years contribute zero coded ties.
    shared[["a", "b"]] = [sorted(pair) for pair in zip(shared.a, shared.b)]
    if shared.duplicated(["a", "b", "year"]).any():
        raise ValueError("Duplicated ATOP dyad-year.")
    years = shared.groupby(["a", "b"]).year.nunique()
    defence = shared[shared.defense == 1].groupby(["a", "b"]).year.nunique()
    pairs["atop_years"] = years.reindex(pairs.index, fill_value=0)
    pairs["defence_years"] = defence.reindex(pairs.index, fill_value=0)
    if not pairs.defence_years.isin([0, len(TREATY_YEARS)]).all():
        raise ValueError(
            "Partial-period defence obligations fall outside Table 11's two groups."
        )
    observed = directed[directed.defense == 1]
    return set(zip(observed.a, observed.b, observed.year))


def summary(label, counts):
    by_direction = counts.directions.value_counts().reindex([0, 1, 2], fill_value=0)
    return {
        "sample": label,
        "pairs": len(counts),
        "none": by_direction[0],
        "one_direction": by_direction[1],
        "both_directions": by_direction[2],
        "both_percent": round(100 * by_direction[2] / len(counts), 1),
        "visits": counts.visits.sum(),
        "median_visits": counts.visits.median(),
        "both_in_same_year": counts.two_way_years.gt(0).sum(),
    }


def case_tables(pairs, ab, all_events, obligations, out):
    """Apply the six-per-direction rule without C and the one-total rule with C."""
    frequent = ab.outbound.ge(6) & ab.inbound.ge(6)
    rare = pairs.visits.le(1) & pairs.defence_years.eq(len(TREATY_YEARS))
    cases = []
    for key, row in pairs[frequent | rare].iterrows():
        a, b = key
        if rare[key]:
            for year in TREATY_YEARS:
                if (a, b, year) not in obligations or (b, a, year) not in obligations:
                    raise ValueError(
                        f"Missing reciprocal defence commitment for {key} in {year}."
                    )
        if row.defence_years:
            status = "Defence obligation"
        elif row.atop_years:
            status = "Other ATOP agreement"
        else:
            status = "No ATOP agreement"
        # The printed tables sort by country name, whereas the analysis uses codes.
        names = [row.country_a, row.country_b]
        totals = [row.outbound, row.inbound]
        higher = [ab.at[key, "outbound"], ab.at[key, "inbound"]]
        if names[0] > names[1]:
            names.reverse()
            totals.reverse()
            higher.reverse()
        cases.append(
            [
                *names,
                status,
                "Frequent" if frequent[key] else "Rare",
                *totals,
                *higher,
                ab.at[key, "two_way_years"],
                all_events.at[key, "visits"],
                sum(higher),
            ]
        )
    columns = [
        "first_country",
        "second_country",
        "ATOP_status_2013_2018",
        "travel",
        "first_to_second",
        "second_to_first",
        "A_B_first_to_second",
        "A_B_second_to_first",
        "A_B_years_both_directions",
        "visits_all_event_types",
        "A_B_total",
    ]
    results = pd.DataFrame(cases, columns=columns)
    results = results.sort_values(
        ["travel", "A_B_total", "first_country", "second_country"],
        ascending=[True, False, True, True],
    )
    in_s8 = results.travel.eq("Frequent")
    in_main = ~in_s8 | results.ATOP_status_2013_2018.eq("No ATOP agreement")
    results[in_main].to_csv(out / "table_12.csv", index=False)
    results[in_s8].to_csv(out / "table_s8.csv", index=False)
    print(
        f"Table 12 includes {(in_main & in_s8).sum()} frequent and {(~in_s8).sum()} rare pairs."
    )
    print(f"Table S8 includes {in_s8.sum()} frequent pairs.")


def treaties(data, visits, countries, path, out):
    short = visits[visits.year.isin(TREATY_YEARS)]
    pairs = pair_counts(short, countries.index)
    obligations = treaty_years(path, countries, pairs)
    pairs = with_names(pairs, countries.name.to_dict())
    pairs.to_csv(out / "pairs_2013_2018.csv")
    defence = pairs.defence_years.gt(0)
    other = pairs.atop_years.gt(0) & ~defence
    no_tie = pairs.atop_years.eq(0)
    table = pd.DataFrame(
        [
            summary("Defence obligation", pairs[defence]),
            summary("No defence obligation", pairs[~defence]),
            summary("Other ATOP agreement", pairs[other]),
            summary("No ATOP agreement", pairs[no_tie]),
            summary("All pairs", pairs),
        ]
    )
    table.to_csv(out / "table_11.csv", index=False)
    print(table.iloc[:, :6].to_string(index=False))

    # All alternative definitions hold the 2013–2018 country set fixed.
    ab = pair_counts(short[~short.grade_c], countries.index)
    all_events = pair_counts(data[data.year.isin(TREATY_YEARS)], countries.index)
    non_us = (pairs.index.get_level_values("a") != "USA") & (
        pairs.index.get_level_values("b") != "USA"
    )
    samples = {
        "Bilateral": pairs,
        "Omit grade C": ab,
        "Host counterpart recorded": pair_counts(
            short[short.counterpart_recorded == "1"], countries.index
        ),
        "All event types": all_events,
        "Ministers": pair_counts(short[short.minister], countries.index),
        "Officers": pair_counts(short[~short.minister], countries.index),
        "Excluding US": pairs[non_us],
    }
    comparisons = []
    for label, counts in samples.items():
        for flag in (True, False):
            mask = defence.reindex(counts.index).eq(flag)
            comparisons.append(
                {"defence_obligation": int(flag), **summary(label, counts[mask])}
            )
    pd.DataFrame(comparisons).to_csv(out / "treaty_sensitivity.csv", index=False)
    case_tables(pairs, ab, all_events, obligations, out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "results")
    parser.add_argument(
        "--atop", type=Path, help="Path to the ATOP 5.1 CSV ZIP archive"
    )
    parser.add_argument(
        "--no-plots", action="store_true", help="Write numerical outputs only"
    )
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    data = read_visits(args.data_dir)
    visits = data[data.bilateral]
    countries = country_table(data)
    cohort, routes, matrix = visit_outputs(data, visits, countries, args.out_dir)
    if args.atop:
        treaties(data, visits, countries.loc[cohort], args.atop, args.out_dir)
    else:
        print(
            "To generate Tables 11, 12 and S8, supply --atop with the ATOP 5.1 CSV archive."
        )
    if not args.no_plots:
        from plot_pairs import draw

        draw(routes, matrix, countries.name.to_dict(), list(YEARS), args.out_dir)


if __name__ == "__main__":
    main()
