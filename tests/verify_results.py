"""Compare regenerated outputs with published counts and key validation estimates."""

import argparse
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "results"


def read(name):
    return pd.read_csv(OUT / f"{name}.csv", keep_default_na=False)


def compare(name, actual, expected):
    if actual != expected:
        raise ValueError(f"{name} gave {actual!r}. Expected {expected!r}.")


def check_tables():
    counts = read("checks").set_index("measure")["count"]
    for measure, value in {
        "visits": 22041,
        "reports": 39937,
        "source_addresses": 25210,
        "published_addresses": 24694,
        "multiple_addresses": 7092,
        "multiple_domains": 5982,
        "day_precision": 18916,
        "day_precision_explicit": 11841,
        "v6_source_discrepancies": 222,
        "visits_with_restored_reports": 43,
        "restored_reports": 62,
        "recount_increased": 175,
        "recount_decreased": 4,
        "initial_other_four_star": 1749,
        "retained_ranks_changed": 227,
        "officers_outside_scope": 253,
        "officers_restored": 3,
        "v7_entries_combined": 110,
        "v8_visits_affected": 108,
        "probable_matches": 5,
        "unresolved_visits": 229,
        "unresolved_pairs": 120,
    }.items():
        compare(measure, counts.loc[measure], value)
    offices = read("table_01").set_index("category").visits.to_dict()
    compare(
        "Table 1",
        offices,
        {
            "defence_minister": 10262,
            "chief_of_defence": 5446,
            "army_chief": 1836,
            "navy_chief": 1602,
            "air_chief": 1390,
            "other_four_star": 1505,
        },
    )
    compare("Table S1", len(read("table_s1")), 202)
    compare("Table S2", len(read("table_s2")), 46)
    origins = read("publisher_origins").set_index("database_included")
    compare("Outside sources", origins.loc[1, "outside_only"], 9008)
    compare(
        "Publisher sensitivity",
        origins.outside_only_pct.round(1).to_dict(),
        {0: 35.4, 1: 40.9},
    )
    audit = read("audit_summary").query("variable == 'all'").set_index("table")
    for table, expected in [
        ("S6", [332, 209, 37.0, 28.9, 45.0]),
        ("9", [301, 167, 44.5, 37.2, 52.0]),
    ]:
        row = audit.loc[table, ["found", "matched", "missing_pct", "lo", "hi"]]
        compare(f"Table {table}", row.astype(float).round(1).tolist(), expected)
    agreement = read("recoding_agreement")
    for row in agreement.query("field == 'pair'").itertuples():
        compare(f"Reader {row.reader} agreement", [row.k, row.n], [318, 326])
    compare(
        "Day agreement",
        agreement.query("field == 'day_exact'")
        .sort_values("reader")
        .pct.round(1)
        .tolist(),
        [87.2, 87.6],
    )
    overlap = read("list_overlap").groupby("direction").pct
    compare(
        "List comparisons", overlap.size().to_dict(), {"listed": 17, "elsewhere": 15}
    )
    compare(
        "Median overlap",
        overlap.median().round(1).to_dict(),
        {"listed": 40.8, "elsewhere": 72.3},
    )
    capture = read("capture").query("group=='all' and database_included==0")
    compare(
        "Coverage",
        capture[["countries", "visits", "either", "pct", "lo", "hi"]]
        .round(1)
        .values.tolist(),
        [[43, 3308, 3072, 52.2, 48.1, 56.1]],
    )
    compare("Source dates", read("date_checks").visits_multiple_domains.item(), 409)
    yearly = read("directed_years")
    compare(
        "2013–2025 counts",
        [yearly.all_events.sum(), yearly.bilateral.sum()],
        [14442, 10277],
    )
    compare("Figure 14", len(read("figure_14_routes")), 24)
    matrix = read("figure_15_matrix").set_index("origin")
    compare("Figure 15", matrix.shape, (31, 31))
    compare("Figure 15 axes", list(matrix.index), list(matrix.columns))
    compare("Figure 15 count", matrix.values.sum(), 3101)


def check_treaties():
    t = read("table_11").set_index("sample")
    compare(
        "Table 11",
        t.loc[
            ["Defence obligation", "No defence obligation"],
            ["pairs", "both_directions"],
        ].values.tolist(),
        [[181, 84], [1145, 195]],
    )
    cases = read("table_12")
    compare(
        "Table 12", cases.travel.value_counts().to_dict(), {"Rare": 78, "Frequent": 3}
    )
    example = cases.query("first_country=='Israel' and second_country=='United States'")
    compare(
        "Israel and the United States",
        example[
            [
                "first_to_second",
                "second_to_first",
                "A_B_first_to_second",
                "A_B_second_to_first",
            ]
        ].values.tolist(),
        [[17, 14, 16, 12]],
    )
    compare("Table S8", len(read("table_s8")), 20)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--treaties", action="store_true")
    parser.add_argument("--no-plots", action="store_true")
    args = parser.parse_args()
    check_tables()
    if args.treaties:
        check_treaties()
    if not args.no_plots:
        for number in range(1, 16):
            files = list(OUT.glob(f"figure_{number:02d}_*.png"))
            compare(f"Figure {number} file count", len(files), 1)
            with files[0].open("rb") as image:
                compare("PNG signature", image.read(8), b"\x89PNG\r\n\x1a\n")
    print("All selected results agree with the paper.")


if __name__ == "__main__":
    main()
