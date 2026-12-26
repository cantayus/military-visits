# Bilateral visits and treaty obligations

Run the following commands from the repository root. The numerical analysis uses pandas. The charts also use NumPy and Matplotlib. To reproduce the paper’s typography, install Times New Roman in regular and bold styles. The script warns and uses DejaVu Serif if it cannot find Times New Roman. Use `--no-plots` to skip rendering.

```sh
python scripts/pairs.py
```

## Figures 14 and 15

The script joins the visit and variable files by `visit_id`. It retains national officials with country codes for both endpoints during 2013–2025. Of 14,442 records, 10,492 have `event_type` equal to `bilateral_visit`. Omitting 215 records with `multilateral` equal to 1 leaves 10,277 visits. A destination indicates where the official travelled. A zero means that no qualifying report was found.

Outputs appear in `results/`. Use `--out-dir` to choose another directory.

| Output | Interpretation |
| --- | --- |
| `directed_years.csv` | Counts by origin, destination and year. Only years with at least one event appear. The minister and grade C counts refer to bilateral visits. |
| `pairs_2013_2025.csv` | Every pair among 193 places appearing in either role, including pairs without visits. The two codes are in alphabetical order. Outbound runs from a to b, inbound from b to a. The two-way year count requires at least one visit in each direction in the same year. |
| `country_coverage.csv` | Countries meeting the annual coverage criterion in each period. |
| `figure_14_routes.csv` and `.png` | Twelve pairs ranked by combined visits. Ties follow the alphabetical order of the codes. Each pair occupies two rows, one per direction. |
| `figure_15_matrix.csv` and `.png` | Visits among the 31 countries with at least one bilateral arrival and one departure in every year. Any partner qualifies a country for inclusion. Only travel within the group enters the matrix. Both axes follow the English country names. Rows give origins and columns give destinations. |

## Tables 11, 12 and S8

Obtain the [ATOP 5.1 CSV archive](https://www.atopdata.org/data.html) separately. Keep it outside the repository. Pass the path to the downloaded ZIP in place of the example below. The script reads the undirected and directed dyad-year files directly from the archive.

```sh
python scripts/pairs.py --atop ../atop51.zip
```

The treaty comparison stops in 2018, the final year of ATOP 5.1. The coverage check uses only 2013–2018, yielding 52 countries and 1,326 pairs. The script matches countries by Correlates of War codes and year and counts absent pair-years in the ATOP list as years without a coded agreement. A defence obligation applies if either country has undertaken to defend the other. Among these pairs, 181 had such an obligation throughout the period and 1,145 had none. The [ATOP documentation](https://www.atopdata.org/documentation.html) describes the distinction between defence obligations and other treaty provisions.

- `pairs_2013_2018.csv` reports bilateral visits, years with any ATOP agreement and years with a defence obligation. The country set remains fixed for alternative visit definitions.
- `table_11.csv` reports pairs with visits in neither, one or both directions. The two subgroups with other agreements and no agreement divide the row without a defence obligation. Percentages use all pairs in each row.
- `table_12.csv` covers three pairs with frequent travel and no shared ATOP agreement and 78 pairs with rare travel and reciprocal defence obligations. Frequent travel requires at least six bilateral visits each way in grades A and B. Rare travel allows at most one bilateral visit in total across all grades. The script checks the reciprocal obligations for all six years in the directed ATOP file.
- `table_s8.csv` includes all 20 frequent pairs. In both case tables the countries are ordered by full name. The first two directional counts cover all grades. The columns beginning with `A_B_` omit grade C.
- `treaty_sensitivity.csv` repeats the comparison by office and for alternative definitions of travel, including visits with a recorded counterpart. It also reports results excluding pairs involving the United States.

Visiting a country does not establish a treaty commitment. These classifications describe agreements in the specified period and do not measure current alliance status.

**Treaty data citation**

Alliance Treaty Obligations and Provisions Project. 2022. *ATOP, version 5.1*. [Data and documentation](https://www.atopdata.org/).

Leeds, Brett Ashley, Jeffrey M. Ritter, Sara McLaughlin Mitchell and Andrew G. Long. 2002. [Alliance Treaty Obligations and Provisions, 1815–1944](https://doi.org/10.1080/03050620213653). *International Interactions* 28, 237–260.
