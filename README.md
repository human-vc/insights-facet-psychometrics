# Measurement properties of Anthropic Insights facet batteries

A polychoric refit of the Oxford affect battery released with
["Enabling independent research on how people use Claude"](https://www.anthropic.com/research/enabling-independent-research).

Insights returns, for every pair of facets, the joint distribution of their answer
levels. Treating each facet as a test item and each conversation as a respondent,
those pairwise tables are sufficient for limited-information factor estimation.
No conversation-level data is needed.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figure-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="figure-light.png">
  <img alt="Scree plot of the polychoric eigenvalues against the 95th percentile of random data; the observed curve crosses the threshold at factor three." src="figure-light.png">
</picture>

## Findings

| | |
|---|---|
| Pairs recovering <90% of the item marginal | 96 of 120, lowest 3.0% |
| Table totals across pairs | 767 to 217,840, a 284x spread |
| Smallest eigenvalue | −0.428, 95% [−0.464, −0.395], 0 of 2000 draws ≥ 0 |
| Factors retained by parallel analysis | 2 |
| Omega, 16 items vs best 3 | 0.967 vs 0.968 |
| Largest loading | +1.006, improper, on an item 95.7% `not_applicable` |
| corr(\|loading\|, `not_applicable` rate) | +0.336 |

Suppression and `not_applicable` remove different amounts from every pair, so each
correlation sits on a different subsample and the matrix is not positive
semi-definite. That is structural rather than sampling noise. The battery resolves
to two factors, not one, and length buys no reliability: thirteen of sixteen items
are redundant. The item carrying the largest loading is the one that almost never
fires.

## Reproducing

    pip install -r requirements.txt
    python fetch_data.py
    python analyze.py data/oxford_clusters.csv

`analyze.py` verifies the reconstruction before modelling anything: reconstructed
tables are symmetric across all 120 pairs (`joint(A,B) == joint(B,A)ᵀ`, worst
disagreement 0.000%). It writes `fig_scree.tex`. `build_figure.py` writes `figure-light.tex` and `figure-dark.tex`, compiles both, and rasterises each at 400 dpi.

## Limitations

Correlations are two-step polychoric estimates from bivariate margins, not full
information maximum likelihood. Because pairs sit on different bases, the matrix is
not a single-sample correlation matrix, which drives the second finding and
qualifies the rest. The log scale on the figure is deliberate; on a linear axis the
first eigenvalue hides the crossing. The dark variant uses the lighter Okabe-Ito
pair, since the paper's blue falls to 3.65:1 against GitHub's dark canvas. Results describe one released dataset from a
fixed April–May 2026 window and do not generalise to Claude traffic.

Source data released by Anthropic under CC BY 4.0. Code MIT.
