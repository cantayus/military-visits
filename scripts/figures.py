"""Reproduce Figures 1–13 from version 8. Run validation.py first."""

import warnings
from pathlib import Path
from types import SimpleNamespace

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, PathPatch, Rectangle
from matplotlib.path import Path as MPath
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
WORLD_MAP = ROOT / "assets" / "world.geojson"

W2, W1 = 7.2, 3.5  # two columns and one column, in inches (183 and 89 mm)
INK, GREY, LIGHT, PALE = "#1B2A3A", "#6B6B6B", "#C9D0D6", "#EDF0F2"
CHIEF, MINI, ALL_ = "#1F5A92", "#C8641B", "#3A3A3A"
ACC = [
    "#0F5E59",
    "#5FB0A6",
    "#E2B45C",
    "#B9785A",
    "#9AA1A8",
]  # source access, best to none
ALARM = "#B3262E"  # only for errors and removed records


def style():
    from matplotlib import font_manager

    font = "Times New Roman"
    try:
        font_manager.findfont(
            font_manager.FontProperties(family=font), fallback_to_default=False
        )
    except ValueError:
        warnings.warn(
            "Times New Roman is unavailable. Using DejaVu Serif for the figures."
        )
        font = "DejaVu Serif"
    plt.rcParams.update(
        {
            "font.family": font,
            "font.serif": [font],
            "font.sans-serif": [font],
            "mathtext.fontset": "custom",
            "mathtext.rm": font,
            "mathtext.it": font + ":italic",
            "mathtext.bf": font + ":bold",
            "font.size": 8,
            "axes.titlesize": 9,
            "axes.labelsize": 8,
            "xtick.labelsize": 7.5,
            "ytick.labelsize": 7.5,
            "legend.fontsize": 7.5,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.linewidth": 0.7,
            "axes.edgecolor": INK,
            "text.color": INK,
            "axes.labelcolor": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "xtick.direction": "out",
            "ytick.direction": "out",
            "xtick.major.size": 3,
            "ytick.major.size": 3,
            "xtick.major.width": 0.7,
            "ytick.major.width": 0.7,
            "legend.frameon": False,
            "axes.titlelocation": "left",
            "savefig.dpi": 400,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.04,
            "figure.facecolor": "white",
            "pdf.fonttype": 42,
        }
    )


def letter(ax, s, x=0, y=1.0, dx=-20, dy=6):
    ax.annotate(
        s,
        (x, y),
        xycoords="axes fraction",
        xytext=(dx, dy),
        textcoords="offset points",
        fontsize=10,
        fontweight="bold",
        ha="left",
        va="bottom",
    )


K = FuncFormatter(lambda v, p: f"{round(v):,}")
PC = FuncFormatter(lambda v, p: f"{v * 100:.0f}%")

REG = {
    "North America": "USA CAN GRL BMU",
    "Latin America and Caribbean": "MEX GTM BLZ SLV HND NIC CRI PAN CUB HTI DOM JAM BHS BRB TTO GRD LCA VCT ATG DMA KNA PRI COL VEN GUY SUR ECU PER BOL BRA PRY URY ARG CHL GUF ABW CUW TCA FLK CYM VIR",
    "Western and Northern Europe": "GBR IRL FRA DEU NLD BEL LUX CHE AUT LIE MCO DNK NOR SWE FIN ISL FRO",
    "Southern Europe": "ESP PRT ITA MLT GRC CYP AND SMR VAT GIB",
    "Eastern Europe and Balkans": "POL CZE SVK HUN ROU BGR SVN HRV BIH SRB MNE MKD ALB XKX EST LVA LTU UKR MDA BLR RUS",
    "Caucasus and Central Asia": "GEO ARM AZE KAZ KGZ TJK TKM UZB MNG",
    "Middle East": "TUR SYR LBN ISR PSE JOR IRQ IRN SAU YEM OMN ARE QAT BHR KWT",
    "North Africa": "EGY LBY TUN DZA MAR SDN ESH",
    "Sub-Saharan Africa": "MRT MLI NER TCD SEN GMB GNB GIN SLE LBR CIV BFA GHA TGO BEN NGA CMR GNQ GAB COG COD CAF AGO STP CPV ETH ERI DJI SOM KEN UGA RWA BDI TZA MOZ MWI ZMB ZWE BWA NAM ZAF LSO SWZ MDG COM MUS SYC SSD REU MYT",
    "South Asia": "IND PAK BGD LKA NPL BTN MDV AFG",
    "East Asia": "CHN TWN HKG MAC JPN KOR PRK",
    "Southeast Asia": "SGP MYS IDN THA VNM LAO KHM MMR PHL BRN TLS",
    "Oceania": "AUS NZL PNG FJI SLB VUT WSM TON TUV KIR NRU PLW FSM MHL GUM PYF NCL ASM MNP COK NIU",
}
R_OF = {c: r for r, s in REG.items() for c in s.split()}
TERR = {
    "GRL",
    "BMU",
    "PRI",
    "GUF",
    "ABW",
    "CUW",
    "TCA",
    "FLK",
    "CYM",
    "VIR",
    "GIB",
    "FRO",
    "ESH",
    "REU",
    "MYT",
    "HKG",
    "MAC",
    "GUM",
    "PYF",
    "NCL",
    "ASM",
    "MNP",
    "COK",
    "NIU",
}
JUR = [
    c for c in R_OF if c not in TERR
]  # 193 UN members, Holy See, Palestine, Kosovo, Taiwan
OFFICIAL = {
    "defence_ministry",
    "military_hq",
    "armed_force",
    "government",
    "government_open_data",
}


def wilson(k, n, z=1.96):
    p = k / n
    c = (p + z * z / 2 / n) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / (1 + z * z / n)
    return p, c - h, c + h


SMALL = {
    "ATG": (-61.8, 17.1),
    "BHR": (50.55, 26.07),
    "BRB": (-59.55, 13.2),
    "COM": (43.35, -11.7),
    "CPV": (-23.6, 15.1),
    "FSM": (158.2, 6.9),
    "GRD": (-61.7, 12.1),
    "KIR": (173, 1.4),
    "KNA": (-62.7, 17.3),
    "LCA": (-60.97, 13.9),
    "LIE": (9.55, 47.15),
    "MDV": (73.2, 3.2),
    "MHL": (171.2, 7.1),
    "MLT": (14.4, 35.9),
    "MUS": (57.55, -20.3),
    "NRU": (166.9, -0.53),
    "PLW": (134.6, 7.5),
    "SGP": (103.8, 1.35),
    "STP": (6.6, 0.2),
    "SYC": (55.45, -4.65),
    "TON": (-175.2, -21.2),
    "VAT": (12.45, 41.9),
    "WSM": (-172.1, -13.8),
    "AND": (1.6, 42.5),
    "DMA": (-61.35, 15.4),
    "MCO": (7.42, 43.73),
    "SMR": (12.46, 43.94),
    "TUV": (179.2, -8.5),
    "VCT": (-61.2, 13.25),
    "GUM": (144.8, 13.45),
    "GIB": (-5.35, 36.14),
    "PYF": (-149.4, -17.65),
    "TCA": (-71.8, 21.7),
}


def world():
    import geopandas as gpd
    from shapely.geometry import Point

    w = gpd.read_file(WORLD_MAP)
    w.loc[w.name == "Kosovo", "iso_a3"] = "XKX"
    w = w[w.iso_a3 != "ATA"]
    prj = "+proj=robin +lon_0=11"
    # cut at the antimeridian of the shifted projection
    from shapely.geometry import box

    w["geometry"] = w.geometry.intersection(box(-168.9, -58, 180, 84)).buffer(0)
    pts = gpd.GeoSeries({c: Point(*xy) for c, xy in SMALL.items()}, crs=4326)
    rep = gpd.GeoSeries(w.set_index("iso_a3").representative_point(), crs=4326)
    fix = {
        "USA": (-98, 39),
        "CAN": (-105, 58),
        "RUS": (95, 62),
        "FRA": (2.5, 46.6),
        "NOR": (9, 61),
        "CHL": (-71, -33),
        "IDN": (113, -1),
        "MYS": (102.2, 4),
        "NZL": (175.5, -39.5),
        "GBR": (-1.5, 52.8),
        "JPN": (138.5, 36.5),
        "ITA": (12.7, 42.8),
        "VNM": (108, 14.5),
        "HRV": (16.2, 45.4),
        "PHL": (121, 15.5),
        "BEL": (4.6, 50.6),
    }
    for c, xy in fix.items():
        rep[c] = Point(*xy)
    allp = pd.concat([rep[~rep.index.duplicated()], pts[~pts.index.isin(rep.index)]])
    allp = gpd.GeoSeries(allp, crs=4326).to_crs(prj)
    return w.to_crs(prj), allp


def bare(ax):
    ax.set_axis_off()
    ax.set_aspect("equal")


def ranked(d):
    """Cumulative distinct visits as publishers enter in order of their coverage."""
    g = d.rep[d.rep.domain_id != ""].groupby("domain_id").visit_id.agg(set)
    got, cum = set(), []
    for k in g.map(len).sort_values(ascending=False, kind="stable").index:
        got |= g[k]
        cum.append(len(got))
    return np.array(cum)


CATS = [
    ("defence_minister", "Defence ministers", MINI),
    ("chief_of_defence", "Chiefs of defence", CHIEF),
    ("army_chief", "Army chiefs", CHIEF),
    ("navy_chief", "Navy chiefs", CHIEF),
    ("air_chief", "Air force chiefs", CHIEF),
    ("other_four_star", "Other four-star officers", CHIEF),
]


def fig5(d):
    m = d.m
    w, p = world()
    fig = plt.figure(figsize=(W2, 5.6))
    mx = max(m.s.value_counts().max(), m.h.value_counts().max())
    LAB = {
        "s": [
            ("USA", "United States\n", -12, 0, "right"),
            ("GBR", "United Kingdom", -3, 12, "right"),
            ("CAN", "Canada", -9, -3, "right"),
            ("JPN", "Japan", 9, 4, "left"),
        ],
        "h": [
            ("USA", "United States\n", -10, 0, "right"),
            ("CHN", "China", 13, 14, "left"),
            ("BEL", "Belgium", -13, 3, "right"),
            ("SGP", "Singapore", -9, -9, "right"),
        ],
    }
    for i, (k, tt, col) in enumerate(
        (
            ("s", "Visits made by each country's officials", "#1F3F66"),
            ("h", "Visits received by each country", "#0F5E59"),
        )
    ):
        ax = fig.add_axes([0.0, 0.515 - 0.49 * i, 0.715, 0.455])
        bare(ax)
        w.plot(ax=ax, color="#E3E7EA", edgecolor="white", linewidth=0.35)
        v = m[k].value_counts()
        v = v[v.index.isin(p.index)]
        ax.scatter(
            [p[c].x for c in v.index],
            [p[c].y for c in v.index],
            s=v.values / mx * 330,
            c=col,
            alpha=0.62,
            edgecolors="white",
            linewidths=0.4,
            zorder=3,
        )
        ax.set_xlim(-1.47e7, 1.66e7)
        ax.set_ylim(-6.3e6, 8.9e6)
        ax.set_title(tt, fontsize=9, x=0.055, pad=5)
        letter(ax, "ab"[i], 0, 1.0, dx=2, dy=4)
        for j, q in enumerate((50, 500, 1500)):
            ax.scatter(
                [],
                [],
                s=q / mx * 330,
                c=col,
                alpha=0.62,
                edgecolors="white",
                linewidths=0.4,
                label=f"{q:,}",
            )
        ax.legend(
            loc="lower left",
            bbox_to_anchor=(0.02, 0.0),
            labelspacing=0.75,
            handletextpad=0.8,
            borderpad=0.3,
        )
        for c, nm, dx, dy, ha in LAB[k]:
            ax.annotate(
                f"{nm}{v[c]:,}" if nm.endswith("\n") else f"{nm} {v[c]:,}",
                (p[c].x, p[c].y),
                xytext=(dx, dy),
                textcoords="offset points",
                ha=ha,
                va="center" if nm.endswith("\n") else "baseline",
                fontsize=7.5,
                zorder=4,
            )
    gs = fig.add_gridspec(
        6, 1, left=0.80, right=0.99, top=0.945, bottom=0.055, hspace=0.42
    )
    t = m.groupby(["category", "y"]).size().unstack(fill_value=0)
    top = t.values.max() * 1.08
    first = None
    for i, (c, lab, col) in enumerate(CATS):
        ax = fig.add_subplot(gs[i], sharex=first, sharey=first)
        first = first or ax
        ax.fill_between(t.columns, t.loc[c], color=col, alpha=0.22, lw=0)
        ax.plot(t.columns, t.loc[c], color=col, lw=1.3)
        ax.text(2000.4, top * 0.97, lab, fontsize=7.5, va="top")
        ax.set_ylim(0, top)
        ax.set_xlim(2000, 2026)
        ax.set_xticks([2000, 2010, 2020])
        ax.set_yticks([0, 400, 800] if top > 800 else [0, 300, 600])
        if i < 5:
            ax.tick_params(labelbottom=False)
        if i == 0:
            ax.set_title("Visits a year", fontsize=9, pad=5)
            letter(ax, "c", 0, 1, dx=-24, dy=4)
    return fig, t


def two_sided(d, lo=2013, hi=2025, databases=False):
    """bilateral visits between countries whose own sources report at least 20 visits as visitor and 20 as host.
    databases=False (the paper's estimate) leaves out reports of research databases, which third parties compile from both sides' sources."""
    m = d.m if databases else d.m.assign(home=d.m.home_x, hosts=d.m.hosts_x)
    B = m[
        (m.s != m.h)
        & (m.g != "C")
        & (m.event_type == "bilateral_visit")
        & m.y.between(lo, hi)
    ]
    own = B[B.home].groupby("s").size()
    hs = B[B.hosts].groupby("h").size()
    good = set(own[own >= 20].index) & set(hs[hs >= 20].index)
    return B[B.s.isin(good) & B.h.isin(good)], good


def capture(a):
    n1, n2, k = a
    N = (n1 + 1) * (n2 + 1) / (k + 1) - 1
    return (n1 + n2 - k) / N, N


def cap_ci(x, R=2000, seed=1):
    g = (
        x.assign(k=x.home & x.hosts)
        .groupby(["s", "h"])[["home", "hosts", "k"]]
        .sum()
        .to_numpy()
    )
    rng = np.random.default_rng(seed)
    b = [capture(g[rng.integers(0, len(g), len(g))].sum(0))[0] for _ in range(R)]
    return (capture(g.sum(0))[0],) + tuple(np.percentile(b, [2.5, 97.5])) + (len(x),)


def fig9(d):
    x, good = two_sided(d)
    n1, n2, k = x.home.sum(), x.hosts.sum(), (x.home & x.hosts).sum()
    cov, N = capture((n1, n2, k))
    nm = dict(zip(d.m.official_iso3, d.m.official_country))
    fig = plt.figure(figsize=(W2, 5.0))
    a = fig.add_axes([0.02, 0.84, 0.96, 0.10])
    seg = [
        (n1 - k, "#1F3F66", "Visitor's side only", "white"),
        (k, "#6F93B8", "Both sides", INK),
        (n2 - k, "#D9C7A3", "Host's side only", INK),
        (N - (n1 + n2 - k), "white", "Estimated, in neither", INK),
    ]
    l = 0
    for v, c, t, tc in seg:
        a.barh(
            0,
            v,
            left=l,
            color=c,
            edgecolor=GREY if c == "white" else c,
            lw=0.8,
            height=0.8,
            hatch="////" if c == "white" else None,
        )
        a.text(
            l + v / 2,
            0,
            f"{round(v):,}",
            ha="center",
            va="center",
            color=tc,
            fontsize=8.5,
            bbox={"fc": "white", "ec": "none", "pad": 1.5} if c == "white" else None,
        )
        a.text(l + v / 2, 0.52, t, ha="center", va="bottom", fontsize=8)
        l += v
    a.axis("off")
    a.set_xlim(0, l)
    a.set_ylim(-0.45, 1.0)
    letter(a, "a", 0, 1, dx=-4, dy=2)
    b = fig.add_axes([0.20, 0.13, 0.27, 0.60])
    G = [
        ("All visits", x),
        None,
        ("Defence ministers", x[~x.uni]),
        ("Military chiefs", x[x.uni]),
        None,
        ("2013–2016", x[x.y <= 2016]),
        ("2017–2020", x[x.y.between(2017, 2020)]),
        ("2021–2025", x[x.y >= 2021]),
    ]
    ys, ls, res = [], [], {}
    y = 0
    for q in G:
        if q is None:
            y -= 0.6
            continue
        p = cap_ci(q[1])
        res[q[0]] = p
        c = {"Defence ministers": MINI, "Military chiefs": CHIEF}.get(q[0], ALL_)
        b.plot(p[1:3], [y, y], color=c, lw=1.8)
        b.plot(p[0], y, {"Defence ministers": "D"}.get(q[0], "o"), color=c, ms=6)
        ys.append(y)
        ls.append(q[0])
        y -= 1
    b.set_yticks(ys)
    b.set_yticklabels(ls)
    b.set_xlim(0, 1)
    b.xaxis.set_major_formatter(PC)
    b.set_xlabel("Estimated share of visits captured\n(95% interval)")
    b.grid(axis="x", color=PALE)
    b.set_axisbelow(True)
    b.tick_params(axis="y", length=0)
    b.spines["left"].set_visible(False)
    letter(b, "b", 0, 1, dx=-96, dy=4)
    c = fig.add_axes([0.655, 0.13, 0.30, 0.60])
    rows = []
    for s in sorted(good):
        z = x[(x.s == s) & x.hosts]
        if len(z) >= 25:
            rows.append((nm.get(s, s), len(z)) + wilson(z.home.sum(), len(z)))
    r = (
        pd.DataFrame(rows, columns=["c", "n", "p", "lo", "hi"])
        .sort_values("p")
        .reset_index(drop=True)
    )
    c.grid(axis="x", color=PALE)
    c.set_axisbelow(True)
    c.hlines(r.index, r.lo, r.hi, color="#6F93B8", lw=1.5)
    c.plot(r.p, r.index, "o", color="#1F3F66", ms=4.5)
    c.set_yticks(r.index)
    c.set_yticklabels(r.c, fontsize=7.5)
    c.set_ylim(-0.7, len(r) - 0.3)
    c.set_xlim(0, 1)
    c.xaxis.set_major_formatter(PC)
    c.set_xlabel(
        "Share of visits reported by hosts that the\nvisitor's own sources also report (95% interval)"
    )
    c.tick_params(axis="y", length=0)
    c.spines["left"].set_visible(False)
    letter(c, "c", 0, 1, dx=-92, dy=4)
    return fig, res, r, (n1, n2, k, cov, N, len(good))


def long_running(d, lo=2002, hi=2025, miss=2):
    m = d.m
    yrs = list(range(2000, 2027))
    own = {}
    for c in sorted(set(m.s) | set(m.h)):
        q = np.array([c in x for x in m.src])
        own[c] = (
            m[q & ((m.s == c) | (m.h == c)).to_numpy()]
            .groupby("y")
            .size()
            .reindex(yrs, fill_value=0)
        )
    own = pd.DataFrame(own).T
    span = list(range(lo, hi + 1))
    L = own[(own[span] > 0).sum(axis=1) >= len(span) - miss].index
    S = set(L)
    q = np.array([bool(({a, b} & S) & x) for a, b, x in zip(m.s, m.h, m.src)])
    return list(L), m[q].groupby("y").size().reindex(yrs, fill_value=0), (own > 0).sum()


def fig10(d):
    m = d.m
    L, lr, cnt = long_running(d)
    tot = m.groupby("y").size()
    yrs = tot.index
    fig, (a, b, c) = plt.subplots(
        1,
        3,
        figsize=(W2, 2.8),
        gridspec_kw={"wspace": 0.42, "width_ratios": [1.15, 1, 1.15]},
    )
    a.plot(yrs, tot, color=INK, lw=1.7)
    a.plot(yrs, lr, color=MINI, lw=1.7, ls=(0, (5, 1.5)))
    a.set_ylim(0, 1950)
    a.yaxis.set_major_formatter(K)
    a.set_ylabel("Visits a year")
    a.text(2014.3, 1230, "All sources", ha="right", fontsize=8)
    a.text(
        2003.2, 45, f"{len(L)} long-running countries", fontsize=7.5, color="#8F4511"
    )
    b.plot(cnt.index, cnt, color="#0F5E59", lw=1.7)
    b.set_ylim(0, 130)
    b.set_ylabel("Countries with a source of their own")
    S = m.groupby("y").agg(
        day=("date_precision", lambda x: (x == "day").mean()),
        name=("named", lambda x: (x == "yes").mean()),
        two=("n_sources", lambda x: (x.astype(int) > 1).mean()),
    )
    for k, lab, col, ls, dy in (
        ("name", "name known", "#1F3F66", "-", 0.035),
        ("day", "exact day", "#4F7CAC", (0, (5, 1.5)), -0.06),
        ("two", "two or more\nsources", GREY, (0, (1, 1)), 0.03),
    ):
        c.plot(S.index, S[k], color=col, lw=1.6, ls=ls)
    c.text(
        2012.5,
        1.0,
        "Name known",
        fontsize=7.5,
        color="#1F3F66",
        ha="right",
        va="bottom",
    )
    c.text(2017.5, 0.72, "Exact day", fontsize=7.5, color="#33597F")
    c.text(
        2017,
        0.245,
        "Two or more\nsources",
        fontsize=7.5,
        color=GREY,
        va="top",
        linespacing=1.0,
    )
    c.set_ylim(0, 1.08)
    c.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1])
    c.yaxis.set_major_formatter(PC)
    c.set_ylabel("Share of visits")
    for x, l in ((a, "a"), (b, "b"), (c, "c")):
        x.set_xlim(2000, 2026.3)
        x.set_xticks([2000, 2010, 2020])
        letter(x, l, dx=-32)
    return fig, L, lr, tot, cnt, S


def fig11(d):
    m = d.m
    q = m[m.date_precision.isin(["day", "month"])].copy()
    q["mo"] = q.date_start.str[5:7].astype(int)
    t = q.groupby(["y", "mo"]).size().unstack(fill_value=0)
    t = t.loc[2010:2026]
    fig = plt.figure(figsize=(W2, 4.9))
    a = fig.add_axes([0.065, 0.42, 0.58, 0.55])
    im = a.imshow(
        t.values, cmap="Blues", aspect="auto", vmin=0, vmax=np.percentile(t.values, 99)
    )
    a.set_xticks(range(12))
    a.set_xticklabels(
        [
            "Jan",
            "Feb",
            "Mar",
            "Apr",
            "May",
            "Jun",
            "Jul",
            "Aug",
            "Sep",
            "Oct",
            "Nov",
            "Dec",
        ]
    )
    a.set_yticks(range(len(t)))
    a.set_yticklabels(t.index)
    a.tick_params(length=0)
    [s.set_visible(False) for s in a.spines.values()]
    for i in range(t.shape[0]):
        for k in range(12):
            a.text(
                k,
                i,
                t.iat[i, k],
                ha="center",
                va="center",
                fontsize=7,
                color="white" if t.iat[i, k] > 0.55 * im.norm.vmax else INK,
            )
    r0 = list(t.index).index(2020)
    a.add_patch(Rectangle((2.5, r0 - 0.5), 2, 1, fill=False, ec=MINI, lw=1.6))
    letter(a, "a", 0, 1, dx=-28, dy=2)
    s = m[(m.h == "SGP") & m.date_precision.isin(["day", "month"])]
    z = (
        s[s.date_start.str[5:10].between("05-25", "06-15")]
        .groupby("y")
        .size()
        .reindex(range(2010, 2027), fill_value=0)
    )
    b = fig.add_axes([0.745, 0.62, 0.25, 0.33])
    b.bar(z.index, z, color="#1F3F66", width=0.72)
    b.set_ylabel("Visits to Singapore,\n25 May to 15 June")
    b.set_xticks([2010, 2015, 2020, 2025])
    b.set_xlim(2009.3, 2026.7)
    b.plot(
        [2020, 2021],
        [0.9, 0.9],
        "x",
        color=MINI,
        ms=4.5,
        mew=1.4,
        label="meeting not held",
    )
    b.legend(loc="lower left", bbox_to_anchor=(-0.04, 0.98), handletextpad=0.1)
    letter(b, "b", 0, 1, dx=-34, dy=2)
    j = lags(d)
    c = fig.add_axes([0.745, 0.10, 0.25, 0.33])
    xs = np.arange(-3, 11)
    F = [(j.lag <= x).mean() for x in xs]
    c.step(xs, F, where="post", color="#1F3F66", lw=1.6)
    c.axvline(0, color=LIGHT, lw=0.8, zorder=0)
    c.set_ylim(0, 1.02)
    c.yaxis.set_major_formatter(PC)
    c.set_xlabel("Days from first day of trip\nto date of report")
    c.set_ylabel("Reports (cumulative)")
    c.set_xticks([-2, 0, 2, 4, 6, 8, 10])
    letter(c, "d", 0, 1, dx=-34, dy=2)
    y = fig.add_axes([0.065, 0.10, 0.58, 0.2])
    mon = q[q.y.between(2010, 2026)].groupby(["h", "mo"]).size().unstack(fill_value=0)
    al = t.sum() / t.values.sum()
    for c_, nm, col, ls in (
        ("SGP", "Singapore", "#1F3F66", "-"),
        ("DEU", "Germany", MINI, (0, (5, 1.5))),
        ("BEL", "Belgium", "#0F5E59", (0, (1, 1))),
    ):
        v = mon.loc[c_] / mon.loc[c_].sum()
        y.plot(range(12), v.values, color=col, lw=1.6, ls=ls, label=nm)
    y.plot(range(12), al.values, color=LIGHT, lw=3, zorder=0, label="All hosts")
    y.set_xticks(range(12))
    y.set_xticklabels(
        [
            "Jan",
            "Feb",
            "Mar",
            "Apr",
            "May",
            "Jun",
            "Jul",
            "Aug",
            "Sep",
            "Oct",
            "Nov",
            "Dec",
        ]
    )
    y.yaxis.set_major_formatter(PC)
    y.set_ylabel("Share of the\nhost's visits")
    y.set_ylim(0, None)
    y.set_xlim(-0.5, 11.5)
    y.legend(
        ncol=4,
        loc="lower left",
        bbox_to_anchor=(0, 0.98),
        columnspacing=1.4,
        handlelength=1.8,
    )
    letter(y, "c", 0, 1, dx=-28, dy=2)
    return fig, t, z, j, mon


MACRO = {
    "North America": "Americas",
    "Latin America and Caribbean": "Americas",
    "Western and Northern Europe": "Europe",
    "Southern Europe": "Europe",
    "Eastern Europe and Balkans": "Europe",
    "Caucasus and Central Asia": "Asia",
    "South Asia": "Asia",
    "East Asia": "Asia",
    "Southeast Asia": "Asia",
    "Middle East": "Middle East and North Africa",
    "North Africa": "Middle East and North Africa",
    "Sub-Saharan Africa": "Sub-Saharan Africa",
    "Oceania": "Oceania",
}
MCOL = {
    "Europe": "#1F5A92",
    "Americas": "#C8641B",
    "Asia": "#B08900",
    "Middle East and North Africa": "#7A4EA3",
    "Sub-Saharan Africa": "#0F7A6C",
    "Oceania": "#5A6470",
    "NATO and EU posts": "#111111",
}
MMARK = {
    "Europe": "o",
    "Americas": "s",
    "Asia": "^",
    "Middle East and North Africa": "D",
    "Sub-Saharan Africa": "v",
    "Oceania": "P",
    "NATO and EU posts": "*",
}


def macro(c):
    return MACRO.get(
        R_OF.get(c),
        "NATO and EU posts" if c in ("NATO", "European Union", "EU") else None,
    )


STAGES = [
    ("A", "Country searches"),
    ("B", "Archive searches"),
    ("C", "Website searches"),
    ("U", "Update of 22 December"),
    ("M", "Found while joining"),
    ("AU", "Closing audit of version 3"),
    ("G1", "Gap filling, round 1"),
    ("G2", "Gap filling, round 2"),
    ("G3", "Gap filling, round 3"),
]  # the nine stages, in the order in which the work was done

STAGE_CODES = dict(
    zip(
        (
            "country",
            "archive",
            "website",
            "update",
            "linkage",
            "audit",
            "round_1",
            "round_2",
            "round_3",
        ),
        (code for code, _ in STAGES),
        strict=True,
    )
)


def stages(d):
    """reports and visits of each stage: visits that were new when the stage was added, and visits already held that it reported again"""
    r = d.rep.assign(st=d.rep.stage.map(STAGE_CODES))
    assert r.st.notna().all()
    held, rows = set(), []
    for k, lab in STAGES:
        v = set(r[r.st == k].visit_id)
        rows.append(
            (k, lab, int((r.st == k).sum()), len(v), len(v - held), len(v & held))
        )
        held |= v
    return pd.DataFrame(
        rows, columns=["stage", "label", "reports", "visits", "new", "again"]
    )


def load_data():
    def read(name):
        return pd.read_csv(DATA / (name + ".csv"), dtype=str, keep_default_na=False)

    m = read("visits")
    m["y"] = m.year.astype(int)
    m["s"] = m.official_iso3.where(m.official_iso3 != "", m.official_country)
    m["h"] = m.host_iso3
    m["uni"] = m.category != "defence_minister"
    m["g"] = m.grade
    d = SimpleNamespace(m=m, rep=read("reports"), log=read("coverage"))
    m["side"] = m.visit_id.map(
        read("visit_variables").set_index("visit_id").source_side
    )
    sc = d.rep[d.rep.source_country != ""].groupby("visit_id").source_country.agg(set)
    m = d.m
    m["src"] = [x if isinstance(x, set) else set() for x in m.visit_id.map(sc)]
    m["home"] = [a in x for a, x in zip(m.s, m.src)]
    m["hosts"] = [b in x for b, x in zip(m.h, m.src)]
    # The same two columns without the reports of research databases: their source_country is the publisher's country, and they draw on both sides' sources.
    sx = (
        d.rep[(d.rep.source_country != "") & (d.rep.source_type != "research_database")]
        .groupby("visit_id")
        .source_country.agg(set)
    )
    sx = [x if isinstance(x, set) else set() for x in m.visit_id.map(sx)]
    m["home_x"] = [a in x for a, x in zip(m.s, sx)]
    m["hosts_x"] = [b in x for b, x in zip(m.h, sx)]
    return d


def rounds(d):
    return pd.read_csv(DATA / "search_rounds.csv")


def fig1(d):
    names = [k for k, _ in STAGES]
    ns = d.rep.groupby(d.rep.stage.map(STAGE_CODES)).collection_id.nunique()
    nq = rounds(d).queries.sum()
    nl, nmq, nsite, nlist = pd.read_csv(DATA / "search_totals.csv").iloc[0]
    lab = {
        "A": f"Country searches\n{nq - 54:,} queries in five rounds, 54 focused\nqueries, {nl:,} result listings;\n{nmq:,} regional and thematic queries",
        "B": f"Archive searches\n{nlist} official lists, reports and research\ndatabases, {nsite} website groups and\na daily news index",
        "C": "Website searches",
        "U": "Update of 22 December",
        "M": "Found while joining",
        "AU": "Closing audit of version 3",
        "G1": f"Gap filling, round 1: {ns['G1']} sources",
        "G2": f"Gap filling, round 2: {ns['G2']} sources",
        "G3": f"Gap filling, round 3: {ns['G3']} sources",
    }
    dest = [
        "In scope, 2000–2026",
        "Other senior officers",
        "Visits before 2000",
        "Judged wrong, left out",
    ]

    F = (
        pd.read_csv(DATA / "intake.csv")
        .set_index("stage")
        .rename(index=STAGE_CODES)
        .loc[names, ["eligible", "other_officers", "before_2000", "excluded"]]
    )
    F.columns = dest
    fig, ax = plt.subplots(figsize=(W2, 5.7))
    ax.set_xlim(0, 11.6)
    tot = F.values.sum()
    gap = 0.035 * tot
    ax.set_ylim(-tot * 1.50, tot * 0.11)
    ax.axis("off")
    fig.subplots_adjust(0, 0, 1, 1)
    x0, x1, x2, w = 3.95, 6.45, 8.85, 0.15
    pal = {
        "A": "#4F7CAC",
        "B": "#1F3F66",
        "C": "#7FA8A3",
        "U": "#A9B7C6",
        "M": "#8A8F98",
        "AU": "#C8A24A",
        "G1": "#8F4511",
        "G2": "#B9785A",
        "G3": "#DDB59C",
    }
    Ltop, y = {}, 0
    for n in names:
        h = F.loc[n].sum()
        Ltop[n] = y
        ax.add_patch(Rectangle((x0, y - h), w, h, color=pal[n], lw=0))
        big = h > 0.1 * tot
        ax.text(
            x0 - 0.13,
            y - h / 2,
            lab[n] if big else f"{lab[n]}  {h:,}",
            ha="right",
            va="center",
            fontsize=7.5 if big else 8,
            linespacing=1.22,
        )
        if big:
            ax.text(
                x0 + w / 2,
                y + 0.006 * tot,
                f"{h:,}",
                ha="center",
                va="bottom",
                fontsize=7.5,
            )
        y -= h + (0.052 * tot if big else 0.045 * tot)
    Rtop, y = {}, 0
    dcol = {dest[0]: INK, dest[1]: "#7B8794", dest[2]: "#7B8794", dest[3]: ALARM}
    for q in dest:
        h = F[q].sum()
        Rtop[q] = y
        ax.add_patch(Rectangle((x1, y - h), w, h, color=dcol[q], lw=0))
        y -= h + 0.075 * tot

    def ribbon(xa, ya, xb, yb, h, hb, c, al=0.38):
        xm = (xa + xb) / 2
        v = [
            (xa, ya),
            (xm, ya),
            (xm, yb),
            (xb, yb),
            (xb, yb - hb),
            (xm, yb - hb),
            (xm, ya - h),
            (xa, ya - h),
            (xa, ya),
        ]
        ax.add_patch(
            PathPatch(MPath(v, [1, 4, 4, 4, 2, 4, 4, 4, 79]), fc=c, ec="none", alpha=al)
        )

    lo, ro = dict(Ltop), dict(Rtop)
    for q in dest:
        for n in names:
            h = F.loc[n, q]
            if h:
                ribbon(x0 + w, lo[n], x1, ro[q], h, h, pal[n])
                lo[n] -= h
                ro[q] -= h
    vis = len(d.m)
    inrows = F[dest[0]].sum()
    for q in dest[1:]:
        h = F[q].sum()
        ax.text(
            x1 + w + 0.12,
            Rtop[q] - h / 2,
            f"{q}\n{h:,} records",
            va="center",
            fontsize=8,
            linespacing=1.15,
        )
    ribbon(x1 + w, Rtop[dest[0]], x2, 0, vis, vis, INK, 0.16)
    ribbon(
        x1 + w,
        -vis,
        x2,
        -(vis + gap * 1.6),
        inrows - vis,
        inrows - vis,
        "#7B8794",
        0.25,
    )
    ax.add_patch(Rectangle((x2, -vis), w, vis, color=INK, lw=0))
    ax.add_patch(
        Rectangle(
            (x2, -(vis + gap * 1.6) - (inrows - vis)),
            w,
            inrows - vis,
            color="#9AA5B1",
            lw=0,
        )
    )
    c = d.m.uni.sum()
    ax.text(
        x2 + w + 0.12,
        -vis / 2,
        f"{vis:,} visits\n\n{c:,} by military officers\n{vis - c:,} by defence ministers",
        va="center",
        fontsize=8,
        linespacing=1.3,
    )
    ax.text(
        x2 + w + 0.12,
        -(vis + gap * 1.6) - (inrows - vis) / 2,
        f"{inrows - vis:,} further records\nof the same visits",
        va="center",
        fontsize=8,
        linespacing=1.15,
    )
    ax.text(
        x1 + w / 2, 0.006 * tot, f"{inrows:,}", ha="center", va="bottom", fontsize=7.5
    )
    for x, t in (
        (x0 + w / 2, "Records collected"),
        (x1 + w / 2, "Eligibility review"),
        (x2 + w / 2, "Joined and released"),
    ):
        ax.text(
            x, 0.055 * tot, t, ha="center", va="bottom", fontsize=9, fontweight="bold"
        )
    ax.text(
        x0 - 2.0,
        0.055 * tot,
        "Searched and read",
        ha="center",
        va="bottom",
        fontsize=9,
        fontweight="bold",
    )
    return fig, F, (nq, nl, nmq, nlist, nsite)


def fig2(d):
    day = lambda s: pd.Timestamp(s)
    fig = plt.figure(figsize=(W2, 6.2))
    ax = fig.add_axes([0.13, 0.60, 0.84, 0.37])
    EX = [
        ("M-USA-DM-KOR-20170202", "South Korea"),
        ("M-USA-DM-JPN-20170203", "Japan"),
    ]  # first trip abroad of a United States Secretary of Defense, February 2017
    x0, x1 = day("2017-01-30 12:00"), day("2017-02-09 12:00")
    num = matplotlib.dates.date2num
    shown = []
    for i, (vid, h) in enumerate(EX):
        v = d.m[d.m.visit_id == vid].iloc[0]
        R = d.rep[d.rep.visit_id == vid]
        y = -i * 4.3
        dd = (
            R[R.record_date_precision == "day"]
            .assign(
                off=lambda t: ~t.source_type.isin(OFFICIAL | {"official_news_agency"})
            )
            .sort_values(["record_date", "off"])
        )
        for dt_, g_ in dd.groupby("record_date"):
            for jx, r in enumerate(
                g_.itertuples()
            ):  # up to six marks side by side for one day, further rows above them
                row = jx // 6
                inrow = min(6, len(g_) - row * 6)
                tt = day(dt_) + pd.Timedelta(hours=((jx % 6) - (inrow - 1) / 2) * 3.5)
                yy = y + 0.2 + row * 0.66
                if r.source_type in OFFICIAL:
                    ax.plot(tt, yy, "^", color="#8C6BB1", ms=6.2, mew=0)
                elif r.source_type == "official_news_agency":
                    ax.plot(tt, yy, "s", color="#0F5E59", ms=6, mew=0)
                elif r.record_date < v.date_start:
                    ax.plot(tt, yy, "o", mfc="white", mec=GREY, ms=5.5, mew=1.1)
                else:
                    ax.plot(tt, yy, "o", color=GREY, ms=5.5, mew=0)
        a_, b_ = v.date_start, v.date_end or v.date_start
        A, B = day(a_) - pd.Timedelta(hours=11), day(b_) + pd.Timedelta(hours=11)
        ax.add_patch(
            Rectangle((num(A), y - 0.95), num(B) - num(A), 0.55, color=MINI, lw=0)
        )
        ax.text(
            day("2017-01-30 06:00"), y + 0.1, h, ha="right", va="center", fontsize=9
        )
        shown.append((h, a_, b_, len(R), len(dd)))
        ax.text(
            B + pd.Timedelta(hours=4),
            y - 0.68,
            f"{day(a_).day} February"
            if a_ == b_
            else f"{day(a_).day} to {day(b_).day} February",
            va="center",
            fontsize=7.5,
            color="#8F4511",
        )
    ax.set_ylim(-5.9, 2.5)
    ax.set_xlim(x0, x1)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    T = pd.date_range("2017-01-31", "2017-02-09")
    ax.set_xticks(list(T))
    ax.set_xticklabels(["31 Jan", "1 Feb"] + [str(t.day) for t in T[2:]])
    ax.set_xlabel("Date of the report, January and February 2017")
    for t in T:
        ax.axvline(t, color=PALE, lw=0.7, zorder=0)
    H = [
        Line2D(
            [],
            [],
            marker="^",
            color="#8C6BB1",
            ls="",
            ms=6.2,
            label="Official travel table, ministry release or white paper",
        ),
        Line2D([], [], marker="o", color=GREY, ls="", ms=5.5, label="News report"),
        Line2D(
            [],
            [],
            marker="o",
            mfc="white",
            mec=GREY,
            ls="",
            ms=5.5,
            label="News report dated before the visit",
        ),
        Patch(color=MINI, label="Visit as coded"),
    ]
    ax.legend(
        handles=H,
        loc="upper center",
        bbox_to_anchor=(0.45, -0.2),
        ncol=2,
        handletextpad=0.5,
        columnspacing=1.6,
    )
    letter(ax, "a", 0, 1, dx=-62, dy=0)

    hist = pd.read_csv(DATA / "archive_gaps.csv").set_index("gap_days").reports
    g = hist.reindex(range(61), fill_value=0)
    res = pd.Series(
        {w: int(hist.loc[-1] + hist[hist.index > w].sum()) for w in range(15)}
    )
    bg = g.loc[15:60].mean()
    a = fig.add_axes([0.10, 0.075, 0.46, 0.31])
    b = fig.add_axes([0.69, 0.075, 0.28, 0.31])
    a.axvspan(-0.5, 4.5, color="#DCE6EF", lw=0)
    a.axhline(bg, color=MINI, lw=1.1, ls=(0, (4, 2)))
    a.plot(range(31), g.loc[0:30], "o-", color="#1F3F66", ms=4, lw=0.9)
    a.set_yscale("log")
    a.set_yticks([10, 100, 1000])
    a.set_yticklabels(["10", "100", "1,000"])
    a.set_ylim(5, 9000)
    a.text(
        30.4,
        42,
        "dashed line: separate visits,\naverage of days 15 to 60",
        ha="right",
        fontsize=7.5,
        color="#8F4511",
        linespacing=1.1,
    )
    a.text(2, 6300, "joined", ha="center", fontsize=7.5)
    a.set_xlabel(
        "Days between one report and the next\n(same visitor country, office and host)"
    )
    a.set_ylabel("Pairs of consecutive reports")
    a.set_xlim(-0.8, 31)
    letter(a, "b", dx=-40)
    rel = res / res[4] - 1
    b.axhline(0, color=LIGHT, lw=0.8)
    b.plot(rel.index, rel, "o-", color="#1F3F66", ms=4, lw=0.9)
    b.plot(4, 0, "o", color=MINI, ms=6.5, zorder=3)
    b.annotate(
        "window used",
        (4, 0),
        xytext=(6, 9),
        textcoords="offset points",
        fontsize=7.5,
        color="#8F4511",
    )
    b.set_yticks([-0.02, 0, 0.05, 0.10, 0.15])
    b.yaxis.set_major_formatter(
        FuncFormatter(
            lambda v, p: (
                f"{v * 100:+.0f}%".replace("-", "\u2212") if abs(v) > 1e-9 else "0%"
            )
        )
    )
    b.set_xlabel("Window for joining reports (days)")
    b.set_ylabel("Change in number of visits")
    b.set_xticks([0, 2, 4, 6, 8, 10, 12, 14])
    letter(b, "c", dx=-40)
    return fig, g, res, bg, shown


STATUS = [
    ("news or release archive read", "News or release archive read"),
    ("read in part", "Own pages read in part"),
    ("refused automated reading", "Refused automated reading"),
    ("no answer", "No answer, or nothing usable"),
    ("no own source recorded", "No source of its own recorded"),
]
ST_OF = {
    "news or release archive read": 0,
    "read in part": 1,
    "single pages only": 1,
    "refused automated reading": 2,
    "no answer": 3,
    "opened, nothing usable": 3,
    "no own source recorded": 4,
}
ST_COL = ["#0F5E59", "#5FB0A6", "#B3262E", "#E2B45C", "#C9D0D6"]


def status(d):
    L = d.log[d.log.iso3.isin(JUR)]
    return dict(zip(L.iso3, L.reading_status.map(ST_OF)))


def fig3(d):
    cl = status(d)
    w, p = world()
    m = d.m
    fig = plt.figure(figsize=(W2, 6.5))
    ax = fig.add_axes([0.0, 0.46, 1, 0.53])
    bare(ax)
    w["c"] = w.iso_a3.map(cl)
    w.plot(
        ax=ax,
        color=[ST_COL[int(c)] if pd.notna(c) else "#EEF0F2" for c in w.c],
        edgecolor="white",
        linewidth=0.35,
    )
    sm = [c for c in SMALL if c in cl]
    ax.scatter(
        [p[c].x for c in sm],
        [p[c].y for c in sm],
        s=13,
        c=[ST_COL[cl[c]] for c in sm],
        edgecolors=INK,
        linewidths=0.45,
        zorder=3,
    )
    cnt = pd.Series(cl).value_counts().sort_index()
    fig.legend(
        handles=[
            Patch(color=ST_COL[i], label=f"{STATUS[i][1]} ({cnt.get(i, 0)})")
            for i in range(5)
        ],
        loc="upper center",
        bbox_to_anchor=(0.5, 0.478),
        ncol=3,
        columnspacing=1.6,
        handlelength=1.1,
    )
    letter(ax, "a", 0, 0.97, dx=4, dy=0)
    bx = fig.add_axes([0.27, 0.045, 0.62, 0.28])
    q = m[m.s.map(R_OF).notna()].copy()
    q["r"] = q.s.map(R_OF)
    q["via"] = q.side.map({"visitor": "own", "both": "both", "host": "host"}).fillna(
        "third"
    )
    t = pd.crosstab(q.r, q.via)[["own", "both", "host", "third"]]
    n = t.sum(axis=1)
    t = t.div(n, axis=0)
    t["k"] = t.own + t.both
    t = t.sort_values("k")
    left = np.zeros(len(t))
    col = {"own": "#1F3F66", "both": "#6F93B8", "host": "#D9C7A3", "third": "#C3C8CD"}
    lab = {
        "own": "Visitor's side only",
        "both": "Both sides",
        "host": "Host's side only",
        "third": "Neither side",
    }
    for k in ["own", "both", "host", "third"]:
        bx.barh(range(len(t)), t[k], left=left, color=col[k], height=0.74, label=lab[k])
        left += t[k].values
    bx.set_yticks(range(len(t)))
    bx.set_yticklabels(t.index)
    bx.set_xlim(0, 1)
    bx.xaxis.set_major_formatter(PC)
    bx.set_xlabel("Share of visits by reporting source")
    bx.spines["left"].set_visible(False)
    bx.tick_params(axis="y", length=0)
    for i, r in enumerate(t.index):
        bx.text(1.015, i, f"{n[r]:,}", va="center", fontsize=7.5)
    bx.text(1.015, len(t) - 0.25, "Visits", va="bottom", fontsize=7.5)
    bx.legend(
        ncol=4,
        loc="lower left",
        bbox_to_anchor=(-0.02, 1.0),
        columnspacing=1.1,
        handlelength=1.1,
        handletextpad=0.4,
    )
    letter(bx, "b", 0, 1, dx=-128, dy=8)
    return fig, cnt, t


# Visits identified in successive searches
def fig4(d):
    co = stages(d)
    lab = {"A": "Country searches", "B": "Archive searches", "C": "Website searches"}
    fig = plt.figure(figsize=(W2, 6.3))
    a = fig.add_axes([0.22, 0.485, 0.75, 0.475])
    run = 0
    for i, r in co.iterrows():
        y = -i
        nw, cf = int(r.new), int(r.again)
        a.barh(y, nw, left=run, height=0.62, color="#1F3F66")
        a.barh(y, cf, left=run - cf, height=0.62, color="#A9C0D8")
        a.text(
            run + nw + 250,
            y,
            (f"+{nw:,} new" if i else f"{nw:,}")
            + (f", {cf:,} again" if 0 < cf < 1000 else ""),
            va="center",
            fontsize=7.5,
        )
        if cf >= 1000:
            a.text(
                run - cf / 2,
                y,
                f"{cf:,}",
                va="center",
                ha="center",
                fontsize=7,
                color=INK,
            )
        if i < len(co) - 1:
            a.plot([run + nw] * 2, [y - 0.31, y - 0.69], color=GREY, lw=0.6)
        run += nw
    a.set_yticks([-i for i in range(len(co))])
    a.set_yticklabels(
        [lab.get(k, l) for k, l in zip(co.stage, co.label)], linespacing=1.05
    )
    a.tick_params(axis="y", length=0)
    a.spines["left"].set_visible(False)
    a.set_xlim(0, 26200)
    a.xaxis.set_major_formatter(K)
    a.set_xlabel("Distinct visits held after each stage")
    a.legend(
        handles=[
            Patch(color="#1F3F66", label="Visits new at this stage"),
            Patch(
                color="#A9C0D8",
                label="Visits already held that the stage reported again",
            ),
        ],
        loc="lower left",
        bbox_to_anchor=(0.0, 1.0),
        ncol=2,
        columnspacing=1.6,
    )
    letter(a, "a", 0, 1, dx=-112, dy=8)
    r = rounds(d)
    b = fig.add_axes([0.09, 0.075, 0.36, 0.245])
    v = r["first"] / r.queries * 100
    x = np.arange(len(r))
    b.vlines(x, 0, v, color=LIGHT, lw=2)
    b.plot(x, v, "o", color="#1F3F66", ms=6)
    for i, z in enumerate(v):
        b.text(i, z + v.max() * 0.04, f"{z:.0f}", ha="center", fontsize=7.5)
    b.set_xticks(x)
    b.set_xticklabels(["1", "2", "3", "4", "5", "Follow-up"])
    b.set_xlabel("Country search round")
    b.set_ylabel("First URL matches\nper 100 queries")
    b.set_ylim(0, v.max() * 1.16)
    b.set_xlim(-0.5, 5.6)
    letter(b, "b", 0, 1, dx=-34, dy=2)
    cum = ranked(d)
    c = fig.add_axes([0.60, 0.075, 0.37, 0.245])
    N = len(cum)
    c.plot(np.arange(1, N + 1), cum / cum[-1], color="#1F3F66", lw=1.6)
    c.set_xscale("log")
    c.set_xticks([1, 10, 100, 1000])
    c.set_xticklabels(["1", "10", "100", "1,000"])
    c.set_ylim(0, 1.03)
    c.yaxis.set_major_formatter(PC)
    n90 = int(np.argmax(cum >= 0.9 * cum[-1]) + 1)
    n50 = int(np.argmax(cum >= 0.5 * cum[-1]) + 1)
    for n, s in ((n50, "half of all visits"), (n90, "nine in ten")):
        c.plot(n, cum[n - 1] / cum[-1], "o", color=MINI, ms=5, zorder=3)
        c.annotate(
            f"{n} websites:\n{s}",
            (n, cum[n - 1] / cum[-1]),
            xytext=(7, -20),
            textcoords="offset points",
            fontsize=7.5,
        )
    c.set_xlabel("Websites, from most to least productive")
    c.set_ylabel("Share of visits reported")
    letter(c, "c", 0, 1, dx=-34, dy=2)
    return fig, co, r, (n50, n90, N, cum)


# Geographic flows and the most frequent exchanges
def arc(ax, a, b, bend, **kw):
    """curve from a to b that bulges to the left of the direction of travel"""
    (x0, y0), (x1, y1) = a, b
    cx_, cy_ = (x0 + x1) / 2 - bend * (y1 - y0), (y0 + y1) / 2 + bend * (x1 - x0)
    ax.add_patch(
        PathPatch(
            MPath([(x0, y0), (cx_, cy_), (x1, y1)], [1, 3, 3]),
            fc="none",
            capstyle="round",
            **kw,
        )
    )


def pairs_table(m):
    g = m.groupby(["s", "h"]).size()
    pr = {}
    for (x, y), n in g.items():
        if x != y:
            k = (x, y) if n >= g.get((y, x), 0) else (y, x)
            k = tuple(sorted(k)) if n == g.get((y, x), 0) else k
            pr.setdefault(k, [0, 0])[0 if (x, y) == k else 1] += n
    return g, pr


def fig6(d, least=20):
    m = d.m[d.m.s.map(R_OF).notna() & d.m.h.map(R_OF).notna()]
    w, p = world()
    g, pr = pairs_table(m)
    fig = plt.figure(figsize=(W2, 6.9))
    ax = fig.add_axes([0.0, 0.475, 1, 0.52])
    bare(ax)
    w.plot(ax=ax, color="#E9ECEF", edgecolor="white", linewidth=0.35)
    gg = g[(g >= least)].sort_values()
    gg = gg[[a in p.index and b in p.index and a != b for a, b in gg.index]]
    for (a, b), n in gg.items():
        A, B = (p[a].x, p[a].y), (p[b].x, p[b].y)
        arc(
            ax,
            A,
            B,
            0.22,
            ec=MCOL[macro(a)],
            lw=0.35 + n / 38,
            alpha=0.20 + 0.55 * min(n / 100, 1),
            zorder=2 + n / 1000,
        )
    tot = m.s.value_counts().add(m.h.value_counts(), fill_value=0)
    tot = tot[tot.index.isin(p.index)]
    ends = {x for ab in gg.index for x in ab}
    tt = tot[tot.index.isin(ends)]
    ax.scatter(
        [p[c].x for c in tt.index],
        [p[c].y for c in tt.index],
        s=tt.values / tot.max() * 95 + 3,
        c=[MCOL[macro(c)] for c in tt.index],
        edgecolors="white",
        linewidths=0.4,
        zorder=6,
    )
    ax.set_xlim(-1.47e7, 1.66e7)
    ax.set_ylim(-6.3e6, 8.9e6)
    H = [Line2D([], [], color=MCOL[k], lw=2.2, label=k) for k in list(MCOL)[:6]]
    l1 = ax.legend(
        handles=H,
        title="Visitor's region",
        loc="lower left",
        bbox_to_anchor=(0.005, 0.0),
        handlelength=1.3,
        labelspacing=0.25,
        title_fontsize=7.5,
        alignment="left",
    )
    ax.add_artist(l1)
    H2 = [
        Line2D([], [], color=GREY, lw=0.35 + n / 38, label=f"{n} visits")
        for n in (20, 60, 130)
    ]
    ax.legend(
        handles=H2,
        loc="lower left",
        bbox_to_anchor=(0.385, 0.0),
        handlelength=1.6,
        labelspacing=0.25,
    )
    letter(ax, "a", 0, 0.97, dx=4, dy=0)
    top = sorted(pr.items(), key=lambda z: -sum(z[1]))[:15]
    nm = dict(zip(d.m.official_iso3, d.m.official_country))
    nm.update(dict(zip(d.m.host_iso3, d.m.host_country)))
    b = fig.add_axes([0.36, 0.06, 0.595, 0.335])
    b.set_axisbelow(True)
    b.grid(axis="x", color=PALE, lw=0.8)
    for i, ((x, y), (n1, n2)) in enumerate(top):
        b.plot([n1, n2], [-i, -i], color=LIGHT, lw=2, zorder=1)
        b.plot(n1, -i, "o", color="#1F3F66", ms=5, zorder=3)
        b.plot(n2, -i, "D", color="#E2B45C", mec="#8A6414", mew=0.6, ms=4.6, zorder=2)
    b.set_yticks([-i for i in range(len(top))])
    b.set_yticklabels([f"{nm[x]} and {nm[y]}" for (x, y), _ in top])
    b.tick_params(axis="y", length=0)
    b.spines["left"].set_visible(False)
    b.set_xlabel("Visits in one direction, 2000–2026")
    b.set_xlim(0, None)
    b.legend(
        handles=[
            Line2D(
                [],
                [],
                marker="o",
                color="#1F3F66",
                ls="",
                ms=5,
                label="Visits by the first-named country to the second",
            ),
            Line2D(
                [],
                [],
                marker="D",
                color="#E2B45C",
                mec="#8A6414",
                ls="",
                ms=4.6,
                label="Visits by the second to the first",
            ),
        ],
        loc="lower left",
        bbox_to_anchor=(-0.02, 0.99),
        ncol=2,
        columnspacing=1.5,
        handletextpad=0.4,
    )
    letter(b, "b", 0, 1, dx=-190, dy=2)
    return fig, gg, top


# Network and regional flows
def graph(d, least=12):
    import networkx as nx

    m = d.m[d.m.s != d.m.h]
    g = m.groupby(["s", "h"]).size()
    und = {}
    for (a, b), n in g.items():
        und[tuple(sorted((a, b)))] = und.get(tuple(sorted((a, b))), 0) + n
    G = nx.Graph()
    strength = m.s.value_counts().add(m.h.value_counts(), fill_value=0)
    for (a, b), n in und.items():
        if n >= least and macro(a) and macro(b):
            G.add_edge(a, b, n=n, w=np.log1p(n))
    return G, strength, und, g


def fig12(d, least=12):
    import matplotlib.patheffects as pe
    import networkx as nx

    G, st, _, _ = graph(d, least)
    comp = max(nx.connected_components(G), key=len)
    apart = G.number_of_nodes() - len(comp)
    G = G.subgraph(comp).copy()
    pos = nx.spring_layout(
        G, weight="w", k=2.4 / np.sqrt(len(G)), iterations=800, seed=7
    )
    P = np.array([pos[n] for n in G])
    P = P - np.median(P, axis=0)
    rr = np.hypot(P[:, 0], P[:, 1])
    P = P * ((rr / rr.max()) ** 0.55 / np.maximum(rr, 1e-9))[:, None]
    pos = dict(zip(G, P))  # spread the crowded centre, pull in the outliers
    big = [n for n in G if st[n] >= 250]
    for _ in range(60):  # keep labelled nodes from sitting on top of each other
        for i_, a_ in enumerate(big):
            for b_ in big[i_ + 1 :]:
                v = pos[a_] - pos[b_]
                dist = np.hypot(*v)
                if dist < 0.075:
                    sh = (v / max(dist, 1e-9)) * (0.075 - dist) / 2
                    pos[a_] = pos[a_] + sh
                    pos[b_] = pos[b_] - sh
    fig = plt.figure(figsize=(W2, 9.3))
    ax = fig.add_axes([0.01, 0.43, 0.98, 0.56])
    ax.set_axis_off()
    E = sorted(G.edges(data=True), key=lambda e: e[2]["n"])
    for a, b, q in E:
        ax.plot(
            [pos[a][0], pos[b][0]],
            [pos[a][1], pos[b][1]],
            color="#44546A",
            lw=0.25 + q["n"] / 55,
            alpha=0.10 + 0.5 * min(q["n"] / 120, 1),
            solid_capstyle="round",
            zorder=1,
        )
    mx = st.max()
    for k, colour in MCOL.items():
        ns = [n for n in G if macro(n) == k]
        if ns:
            ax.scatter(
                [pos[n][0] for n in ns],
                [pos[n][1] for n in ns],
                s=[st[n] / mx * 620 + 12 for n in ns],
                c=colour,
                marker="o",
                edgecolors="white",
                linewidths=0.5,
                zorder=3,
                label=k,
            )
    for n in G:
        if st[n] >= 250:
            ax.text(
                pos[n][0],
                pos[n][1],
                n,
                ha="center",
                va="center",
                fontsize=7,
                color=INK,
                zorder=4,
                path_effects=[pe.withStroke(linewidth=1.6, foreground="white")],
            )
    H = [Line2D([], [], marker="o", color=MCOL[k], ls="", ms=6, label=k) for k in MCOL]
    l1 = ax.legend(
        handles=H,
        loc="upper left",
        bbox_to_anchor=(-0.01, 1.02),
        labelspacing=0.3,
        handletextpad=0.2,
    )
    ax.add_artist(l1)
    ax.margins(0.03)
    H2 = [
        Line2D(
            [],
            [],
            color="#44546A",
            lw=0.25 + n / 55,
            alpha=0.7,
            label=f"{n} visits between the two",
        )
        for n in (12, 60, 150)
    ]
    ax.legend(
        handles=H2,
        loc="lower left",
        bbox_to_anchor=(0.0, 0.0),
        handlelength=1.6,
        labelspacing=0.3,
    )
    letter(ax, "a", 0, 1, dx=-2, dy=-2)
    m = d.m[(d.m.s.map(R_OF).notna())]
    o = list(REG)
    t = pd.crosstab(m.s.map(R_OF), m.h.map(R_OF)).reindex(
        index=o, columns=o, fill_value=0
    )
    a = fig.add_axes([0.255, 0.025, 0.70, 0.30])
    a.imshow(
        np.sqrt(t.values),
        cmap="Blues",
        aspect="auto",
        vmin=0,
        vmax=np.sqrt(t.values.max()),
    )
    a.set_xticks(range(13))
    a.set_yticks(range(13))
    a.xaxis.tick_top()
    a.set_xticklabels(o, rotation=40, ha="left", rotation_mode="anchor")
    a.set_yticklabels(o)
    a.tick_params(length=0)
    [s.set_visible(False) for s in a.spines.values()]
    a.set_xticks(np.arange(-0.5, 13), minor=True)
    a.set_yticks(np.arange(-0.5, 13), minor=True)
    a.grid(which="minor", color="white", lw=1)
    a.tick_params(which="minor", length=0)
    lim = np.sqrt(t.values.max()) * 0.58
    for i in range(13):
        for j in range(13):
            a.text(
                j,
                i,
                f"{t.iat[i, j]:,}",
                ha="center",
                va="center",
                fontsize=7.1,
                color="white" if np.sqrt(t.iat[i, j]) > lim else INK,
            )
    a.set_ylabel("Visitor's region", labelpad=4)
    fig.text(0.255, 0.418, "Host's region", fontsize=8)
    letter(a, "b", 0, 1, dx=-136, dy=62)
    return fig, G, st, t, apart


def fig7(d):
    C = pd.read_csv(DATA / "recoding.csv").set_index("case_id")
    A = pd.read_csv(RESULTS / "recoding_agreement.csv")
    A.reader = A.reader.map({1: "first reader", 2: "second reader"})
    A[["pct", "lo", "hi"]] = A[["pct", "lo", "hi"]].round(1)
    fig = plt.figure(figsize=(W2 * 0.955, 6.1))
    a = fig.add_axes([0.20, 0.79, 0.77, 0.145])
    oc = ["read", "refused", "unreachable"]
    lab = [
        "Page opened and read by both readers",
        "Site refuses automated reading",
        "Host not reachable from the reading environment",
        "Page gone, empty or connection error",
    ]
    col = ["#1F3F66", "#B3262E", "#E2B45C", "#C9D0D6"]
    G = ["A", "B", "C"]
    T = pd.crosstab(C.grade, C.outcome.where(C.outcome.isin(oc), "other")).reindex(
        index=G, columns=oc + ["other"], fill_value=0
    )
    for i, gname in enumerate(G):
        left = 0
        for jx, o in enumerate(oc + ["other"]):
            v = T.loc[gname, o]
            a.barh(
                -i,
                v,
                left=left,
                color=col[jx],
                height=0.66,
                label=lab[jx] if i == 0 else None,
            )
            if v >= 12:
                a.text(
                    left + v / 2,
                    -i,
                    str(v),
                    ha="center",
                    va="center",
                    fontsize=7.5,
                    color="white" if jx in (0, 1) else INK,
                )
            left += v
    a.set_yticks([0, -1, -2])
    a.set_yticklabels(
        ["Grade A, 300 drawn", "Grade B, 200 drawn", "Grade C, 100 drawn"]
    )
    a.tick_params(axis="y", length=0)
    a.spines["left"].set_visible(False)
    a.set_xlim(0, 300)
    a.set_xlabel("Sampled visits")
    a.legend(
        loc="lower left",
        bbox_to_anchor=(-0.26, 1.02),
        ncol=2,
        columnspacing=1.4,
        handlelength=1.1,
    )
    letter(a, "a", 0, 1, dx=-132, dy=30)
    b = fig.add_axes([0.38, 0.085, 0.30, 0.47])
    order = [
        "pair",
        "office",
        "name",
        "city",
        "event",
        "day_exact",
        "day_within_one",
        "overlap",
    ]
    names = [
        "Visiting and host country",
        "Office: minister or military chief",
        "Official's name",
        "City",
        "Bilateral or multilateral",
        "Start day identical",
        "Start day within one day",
        "Stays overlap",
    ]
    b.grid(axis="x", color=PALE, lw=0.8)
    b.set_axisbelow(True)
    for i, ms in enumerate(order):
        for rd, off, mk, c in (
            ("first reader", 0.16, "o", "#1F3F66"),
            ("second reader", -0.16, "D", MINI),
        ):
            r = A[(A.reader == rd) & (A.field == ms)].iloc[0]
            b.plot([r.lo, r.hi], [-i + off] * 2, color=c, lw=1.5)
            b.plot(r.pct, -i + off, mk, color=c, ms=4.6)
            if rd == "first reader":
                b.text(101.2, -i, f"{int(r.n)}", va="center", fontsize=7.5)
    b.set_yticks([-i for i in range(len(order))])
    b.set_yticklabels(names)
    b.tick_params(axis="y", length=0)
    b.spines["left"].set_visible(False)
    b.set_xlim(78, 100.6)
    b.set_xticks([80, 85, 90, 95, 100])
    b.xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:.0f}%"))
    b.set_xlabel("Re-coding agrees with the dataset\n(95% interval)")
    b.text(101.2, 0.62, "Visits", fontsize=7.5, va="bottom")
    b.legend(
        handles=[
            Line2D(
                [],
                [],
                marker="o",
                color="#1F3F66",
                ms=4.6,
                lw=1.5,
                label="First reader",
            ),
            Line2D(
                [], [], marker="D", color=MINI, ms=4.6, lw=1.5, label="Second reader"
            ),
        ],
        loc="lower left",
        bbox_to_anchor=(-0.9, 1.01),
        ncol=2,
    )
    letter(b, "b", 0, 1, dx=-190, dy=14)
    c = fig.add_axes([0.80, 0.085, 0.17, 0.47])
    dd = pd.to_numeric(C.r1_day_gap, errors="coerce")
    basis = C.date_basis
    grp = [
        (
            "Visit date stated\non the page",
            basis.isin(["visit_date", "visit_date_in_text"]),
            "#1F3F66",
        ),
        ("Date of the\nrelease used", basis == "publication_date", "#A9C0D8"),
    ]
    x = np.arange(4)
    for jx, (nm, mk, cc) in enumerate(grp):
        v = dd[mk & dd.notna()]
        sh = [(v == 0).mean(), (v == 1).mean(), (v == 2).mean(), (v >= 3).mean()]
        c.bar(x + (jx - 0.5) * 0.4, sh, width=0.38, color=cc, label=f"{nm} ({len(v)})")
    c.set_xticks(x)
    c.set_xticklabels(["0", "1", "2", "3+"])
    c.set_xlabel("Days between start in the\ndataset and in the re-coding")
    c.yaxis.set_major_formatter(PC)
    c.set_ylim(0, 1)
    c.set_ylabel("Share of visits")
    c.legend(
        loc="lower left",
        bbox_to_anchor=(-0.45, 1.0),
        handlelength=1.1,
        labelspacing=0.5,
    )
    letter(c, "c", 0, 1, dx=-40, dy=44)
    return fig, T, A


ORDERED_SERIES = [
    "US Secretary of Defense travel list",
    "UK travel returns",
    "Canadian travel disclosures",
    "Japanese white papers, visits made",
    "Japanese white papers, visits received",
    "Indian annual reports, visits made",
    "Indian annual reports, visits received",
    "NDU China database, visits made",
    "NDU China database, visits received",
    "Diplomatic Outreach data, Italy",
]


def fig8(d):
    z = pd.read_csv(RESULTS / "list_overlap.csv").rename(
        columns={"series": "list", "office": "who", "pct": "p"}
    )
    z[["p", "lo", "hi"]] = z[["p", "lo", "hi"]] / 100
    r = z[z.direction == "listed"]
    v = z[z.direction == "elsewhere"]
    fig = plt.figure(figsize=(W2, 4.5))
    a = fig.add_axes([0.335, 0.13, 0.275, 0.74])
    b = fig.add_axes([0.69, 0.13, 0.275, 0.74])
    y, ticks, labs = 0, [], []
    for x in (a, b):
        x.grid(axis="x", color=PALE, lw=0.8)
        x.set_axisbelow(True)
    for nm in ORDERED_SERIES:
        ys = []
        for who in ("ministers", "chiefs"):
            z, zz = (
                r[(r.list == nm) & (r.who == who)],
                v[(v.list == nm) & (v.who == who)],
            )
            if len(z) == 0 and len(zz) == 0:
                continue
            c, mk = (MINI, "D") if who == "ministers" else (CHIEF, "o")
            for ax_, t in ((a, z), (b, zz)):
                if len(t):
                    q = t.iloc[0]
                    ax_.plot([q.lo, q.hi], [y, y], color=c, lw=1.6)
                    ax_.plot(q.p, y, mk, color=c, ms=5.2)
                    ax_.text(
                        1.03,
                        y,
                        f"{q.n:,}",
                        va="center",
                        fontsize=7,
                        color="#8F4511" if c == MINI else CHIEF,
                    )
            ys.append(y)
            y -= 1
        ticks.append(np.mean(ys))
        labs.append(nm)
        for x in (a, b):
            x.axhline(y + 0.25, color=PALE, lw=0.8)
        y -= 0.5
    for x in (a, b):
        x.set_yticks(ticks)
        x.tick_params(axis="y", length=0)
        x.spines["left"].set_visible(False)
        x.set_xlim(0, 1)
        x.set_ylim(y + 0.6, 1.0)
        x.xaxis.set_major_formatter(PC)
        x.set_xticks([0, 0.25, 0.5, 0.75, 1])
    a.set_yticklabels(labs)
    b.set_yticklabels([])
    a.set_title(
        "Of the visits on the list,\nshare that another source reports",
        fontsize=8,
        pad=6,
    )
    b.set_title(
        "Of the visits other sources report,\nshare that the list also holds",
        fontsize=8,
        pad=6,
    )
    a.set_xlabel("Share (95% interval)")
    b.set_xlabel("Share (95% interval)")
    letter(a, "a", 0, 1, dx=-170, dy=10)
    letter(b, "b", 0, 1, dx=-12, dy=10)
    fig.legend(
        handles=[
            Line2D(
                [],
                [],
                marker="D",
                color=MINI,
                ms=5.2,
                lw=1.6,
                label="Defence ministers",
            ),
            Line2D(
                [], [], marker="o", color=CHIEF, ms=5.2, lw=1.6, label="Military chiefs"
            ),
        ],
        loc="lower left",
        bbox_to_anchor=(0.02, 0.0),
        ncol=2,
    )
    return fig, r, v


def lags(d):
    r = d.rep[
        (d.rep.record_date_kind == "publication date")
        & (d.rep.record_date_precision == "day")
    ]
    v = d.m[(d.m.date_precision == "day") & (d.m.date_basis == "visit_date")][
        ["visit_id", "date_start"]
    ]
    j = r.merge(v, on="visit_id")
    j["lag"] = (
        pd.to_datetime(j.record_date, errors="coerce", format="ISO8601")
        - pd.to_datetime(j.date_start, errors="coerce")
    ).dt.days
    return j[j.lag.between(-10, 15)]


# Military contacts of six countries
EGOS = [
    ("USA", "United States"),
    ("CHN", "China"),
    ("RUS", "Russia"),
    ("GBR", "United Kingdom"),
    ("FRA", "France"),
    ("TUR", "Turkey"),
]  # the five permanent members of the UN Security Council, and Turkey


def ego(d, c, lo=2013, hi=2026):
    """visits made (out) and received (in) by country c, by partner, among visits whose visitor and host differ"""
    m = d.m[(d.m.s != d.m.h) & d.m.y.between(lo, hi)]
    t = (
        pd.DataFrame(
            {
                "out": m[m.s == c].groupby("h").size(),
                "in": m[m.h == c].groupby("s").size(),
            }
        )
        .fillna(0)
        .astype(int)
    )
    t["all"] = t.out + t["in"]
    return t.sort_values(["all", "out"], ascending=False, kind="stable"), m


def ego_table(d, lo=2013, hi=2026, k=12, tie=12):
    """one row per ego: size of the network, partners in both directions, concentration, largest partners, ties among the k largest partners"""
    nm = dict(zip(d.m.official_iso3, d.m.official_country))
    nm.update(dict(zip(d.m.host_iso3, d.m.host_country)))
    rows = []
    show = lambda s: "; ".join(f"{nm.get(i, i)} {n}" for i, n in s.items())
    for c, name in EGOS:
        t, m = ego(d, c, lo, hi)
        top = list(t.index[:k])
        g = m[m.s.isin(top) & m.h.isin(top)].groupby(["s", "h"]).size()
        und = {}
        for (a, b), n in g.items():
            und[frozenset((a, b))] = und.get(frozenset((a, b)), 0) + n
        mine = m[m.s == c]
        o = t.out.sort_values(ascending=False, kind="stable")
        i = t["in"].sort_values(ascending=False, kind="stable")
        rows.append(
            {
                "iso3": c,
                "country": name,
                "visits_made": int(t.out.sum()),
                "hosts": int((t.out > 0).sum()),
                "visits_received": int(t["in"].sum()),
                "visitors": int((t["in"] > 0).sum()),
                "partners": len(t),
                "both_directions": int(((t.out > 0) & (t["in"] > 0)).sum()),
                "share_top5_hosts": o.head(5).sum() / o.sum(),
                "share_made_by_ministers": (~mine.uni).mean(),
                "share_made_own_region": (mine.h.map(macro) == macro(c)).mean(),
                "top_hosts": show(o.head(5)),
                "top_visitors": show(i.head(5)),
                "ties_among_top": sum(n >= tie for n in und.values()),
                "pairs_among_top": k * (k - 1) // 2,
            }
        )
    return pd.DataFrame(rows)


def fig13(d, lo=2013, hi=2026, k=12, tie=12):

    OUTC, INC, TIEC = "#1F3F66", "#C8641B", "#8A939C"
    fig = plt.figure(figsize=(W2, 8.0))
    tab = ego_table(d, lo, hi, k, tie).set_index("iso3")
    order = list(MCOL)
    shown = {}
    lw = lambda n: 0.45 + n / 16
    for q, (c, name) in enumerate(EGOS):
        ax = fig.add_axes(
            [0.004 + (q % 3) * 0.332, 0.668 - (q // 3) * 0.336, 0.328, 0.328]
        )
        ax.set_xlim(-1.78, 1.78)
        ax.set_ylim(-1.72, 1.84)
        ax.set_aspect("equal")
        ax.axis("off")
        t, m = ego(d, c, lo, hi)
        top = t.head(k).copy()
        top["reg"] = [order.index(macro(i)) for i in top.index]
        top = top.sort_values(["reg", "all"], ascending=[True, False], kind="stable")
        ang = np.pi / 2 - 2 * np.pi * np.arange(len(top)) / len(top)
        pos = {i: np.array([np.cos(a), np.sin(a)]) for i, a in zip(top.index, ang)}
        g = m[m.s.isin(top.index) & m.h.isin(top.index)].groupby(["s", "h"]).size()
        und = {}
        for (a, b), n in g.items():
            und[frozenset((a, b))] = und.get(frozenset((a, b)), 0) + n
        for pr, n in und.items():
            if n >= tie:
                a, b = tuple(pr)
                ax.plot(
                    [pos[a][0], pos[b][0]],
                    [pos[a][1], pos[b][1]],
                    color=TIEC,
                    lw=0.3 + n / 70,
                    alpha=0.5,
                    solid_capstyle="round",
                    zorder=1,
                )
        for i, r in top.iterrows():
            P = pos[i]
            if r.out:
                arc(
                    ax,
                    (0, 0),
                    tuple(P),
                    0.13,
                    ec=OUTC,
                    lw=lw(r.out),
                    alpha=0.9,
                    zorder=3,
                )
            if r["in"]:
                arc(
                    ax,
                    tuple(P),
                    (0, 0),
                    0.13,
                    ec=INC,
                    lw=lw(r["in"]),
                    alpha=0.9,
                    zorder=3,
                )
            ax.scatter(
                *P,
                s=20 + r["all"] * 0.75,
                c=MCOL[macro(i)],
                marker=MMARK[macro(i)],
                edgecolors="white",
                linewidths=0.6,
                zorder=5,
            )
            ax.text(
                *(P * 1.36),
                f"{i}\n{r.out}·{r['in']}",
                ha="center",
                va="center",
                fontsize=7,
                linespacing=1.05,
                zorder=6,
            )
        ax.scatter(0, 0, s=330, c=INK, edgecolors="white", linewidths=0.8, zorder=7)
        ax.text(
            0,
            0,
            c,
            color="white",
            ha="center",
            va="center",
            fontsize=7,
            fontweight="bold",
            zorder=8,
        )
        r = tab.loc[c]
        ax.text(-1.52, 1.83, name, fontsize=9, va="top", ha="left")
        letter(ax, "abcdef"[q], 0, 1, dx=1, dy=-11)
        ax.text(
            1.78,
            1.83,
            f"{r.visits_made:,} visits to {r.hosts} hosts\n{r.visits_received:,} visits from {r.visitors}",
            fontsize=7,
            va="top",
            ha="right",
            linespacing=1.15,
            color=GREY,
        )
        shown[c] = top[["out", "in", "all"]]
    cs = [c for c, _ in EGOS]
    M = pd.DataFrame(
        [
            [
                0
                if a == b
                else int(((d.m.s == a) & (d.m.h == b) & d.m.y.between(lo, hi)).sum())
                for b in cs
            ]
            for a in cs
        ],
        index=cs,
        columns=cs,
    )
    a = fig.add_axes([0.085, 0.040, 0.225, 0.225])
    a.imshow(
        np.sqrt(M.values),
        cmap="Blues",
        aspect="auto",
        vmin=0,
        vmax=np.sqrt(M.values.max()),
    )
    a.set_xticks(range(6))
    a.set_yticks(range(6))
    a.xaxis.tick_top()
    a.set_xticklabels(cs)
    a.set_yticklabels(cs)
    a.tick_params(length=0)
    [s.set_visible(False) for s in a.spines.values()]
    a.set_xticks(np.arange(-0.5, 6), minor=True)
    a.set_yticks(np.arange(-0.5, 6), minor=True)
    a.grid(which="minor", color="white", lw=1)
    a.tick_params(which="minor", length=0)
    for i in range(6):
        for j in range(6):
            a.text(
                j,
                i,
                "" if i == j else f"{M.iat[i, j]}",
                ha="center",
                va="center",
                fontsize=7.5,
                color="white"
                if np.sqrt(M.iat[i, j]) > 0.58 * np.sqrt(M.values.max())
                else INK,
            )
    a.set_ylabel("Visitor", labelpad=3)
    fig.text(0.085 + 0.225 / 2, 0.300, "Host", fontsize=8, ha="center")
    letter(a, "g", 0, 1, dx=-44, dy=16)
    H1 = [
        Line2D(
            [],
            [],
            color=OUTC,
            lw=2.4,
            label="Visits by the country's officials to the partner\n(first number under the partner's code)",
        ),
        Line2D(
            [],
            [],
            color=INC,
            lw=2.4,
            label="Visits by the partner's officials to the country\n(second number)",
        ),
        Line2D(
            [],
            [],
            color=TIEC,
            lw=1.2,
            alpha=0.7,
            label=f"{tie} or more visits between two partners",
        ),
    ]
    fig.legend(
        handles=H1,
        loc="upper left",
        bbox_to_anchor=(0.352, 0.305),
        handlelength=1.8,
        labelspacing=0.55,
    )
    H2 = [
        Line2D([], [], color=GREY, lw=lw(n), label=f"{n} visits") for n in (5, 25, 75)
    ]
    fig.legend(
        handles=H2,
        loc="upper left",
        bbox_to_anchor=(0.352, 0.135),
        handlelength=1.8,
        labelspacing=0.45,
    )
    H3 = [
        Line2D([], [], marker=MMARK[k_], color=MCOL[k_], ls="", ms=6, label=k_)
        for k_ in MCOL
    ]
    fig.legend(
        handles=H3,
        title="Partner's region",
        loc="upper left",
        bbox_to_anchor=(0.700, 0.305),
        labelspacing=0.35,
        handletextpad=0.3,
        title_fontsize=7.5,
        alignment="left",
    )
    return fig, tab.reset_index(), shown, M


ORDER = [
    ("figure_01_flow", fig1),
    ("figure_02_joining", fig2),
    ("figure_03_reach", fig3),
    ("figure_04_yield", fig4),
    ("figure_05_maps", fig5),
    ("figure_06_flows", fig6),
    ("figure_07_recoding", fig7),
    ("figure_08_lists", fig8),
    ("figure_09_capture", fig9),
    ("figure_10_time", fig10),
    ("figure_11_events", fig11),
    ("figure_12_network", fig12),
    ("figure_13_ego", fig13),
]


def main():
    required = ("list_overlap.csv", "recoding_agreement.csv")
    if not all((RESULTS / f).is_file() for f in required):
        raise SystemExit(
            "Run python scripts/validation.py before drawing Figures 1–13."
        )
    style()
    data = load_data()
    for name, plot in ORDER:
        fig = plot(data)[0]
        fig.savefig(RESULTS / (name + ".png"))
        plt.close(fig)
        print("Saved", name, flush=True)


if __name__ == "__main__":
    main()
