import itertools
import sys
import numpy as np
from psych import (load, facets, joint, counts, na_rate, matrix,
                   loadings, reverse_key, omega)

PATH = sys.argv[1] if len(sys.argv) > 1 else "data/oxford_clusters.csv"
SEED, NSHOW = 0, 8
rows = load(PATH)
fs = facets(rows)
K = len(fs)
rng = np.random.default_rng(SEED)

sym, rec, tot = [], [], []
for a, b in itertools.combinations(fs, 2):
    M = joint(rows, a, b)
    if M.sum() == 0:
        continue
    sym.append(np.abs(M - joint(rows, b, a).T).sum() / M.sum())
    m = sum(v for k, v in counts(rows, a).items() if k in [str(i) for i in range(1, 7)])
    rec.append(M.sum() / m)
    tot.append(M.sum())
sym, rec, tot = np.array(sym), np.array(rec), np.array(tot)

print(f"CHECKS  {len(sym)} pairs")
print(f"  symmetry, worst disagreement   {100*sym.max():.3f}%   {'PASS' if sym.max() <= 0.01 else 'FAIL'}")
print(f"  pairs recovering <90% marginal {(rec < 0.9).sum()} of {len(rec)}, lowest {100*rec.min():.1f}%")
print(f"  table totals                   {tot.min():.0f} to {tot.max():.0f}, {tot.max()/tot.min():.0f}x spread")

P, N = matrix(rows, fs)
ev = np.linalg.eigvalsh(P)[::-1]
SE = np.where(N > 0, (1 - P ** 2) / np.sqrt(np.where(N > 0, N, 1)), 0.0)
np.fill_diagonal(SE, 0)
mins = []
for _ in range(2000):
    E = rng.standard_normal((K, K)) * SE
    E = (E + E.T) / 2
    np.fill_diagonal(E, 0)
    mins.append(np.linalg.eigvalsh(P + E).min())
mins = np.array(mins)

n_sim = min(int(np.median(N[N > 0])), 4000)
p95 = np.percentile([np.linalg.eigvalsh(np.corrcoef(rng.standard_normal((n_sim, K)).T))[::-1]
                     for _ in range(500)], 95, axis=0)
keep = int(sum(ev[i] > p95[i] for i in range(K)))

Pk = reverse_key(P)
L = loadings(Pk)
order = np.argsort(-L)
nas = np.array([na_rate(rows, f) for f in fs])

print(f"\nRESULTS  {K} items")
print(f"  eigenvalues 1-3                {ev[0]:.3f}  {ev[1]:.3f}  {ev[2]:.3f}")
print(f"  smallest eigenvalue            {ev[-1]:+.3f}, 95% [{np.percentile(mins,2.5):+.3f}, {np.percentile(mins,97.5):+.3f}], {100*(mins>=0).mean():.2f}% of draws >= 0")
print(f"  factors retained               {keep}  (random p95: {p95[0]:.3f} {p95[1]:.3f} {p95[2]:.3f})")
print(f"  omega, all {K} items            {omega(Pk):.3f}")
print(f"  omega, best 3 items            {omega(Pk[np.ix_(sorted(order[:3]), sorted(order[:3]))]):.3f}")
for i in range(K):
    if abs(L[i]) > 1.0:
        print(f"  improper loading               {fs[i]}  {L[i]:+.3f}, {nas[i]:.1f}% not_applicable")
print(f"  corr(|loading|, NA rate)       {np.corrcoef(np.abs(L), nas)[0,1]:+.3f}")

obs = " ".join(f"({i+1},{ev[i]:.3f})" for i in range(NSHOW))
ran = " ".join(f"({i+1},{p95[i]:.3f})" for i in range(NSHOW))
open("fig_scree.tex", "w").write(f"""\\begin{{tikzpicture}}
  \\begin{{axis}}[causalre wide, height=4.6cm,
    xmin=0.5, xmax={NSHOW}.5, xtick={{1,2,3,4,5,6,7,8}}, xlabel={{factor}},
    ymode=log, ymin=0.25, ymax=14, ytick={{0.25,0.5,1,2,4,8}},
    yticklabels={{0.25,0.5,1,2,4,8}}, ylabel={{eigenvalue}},
    legend to name=leg:scree, legend columns=2]
    \\addplot[cNYC, line width=1.0pt, mark=*, mark size=1.4pt] coordinates {{{obs}}};
    \\addlegendentry{{observed}}
    \\addplot[cSF, dashed, line width=1.0pt, mark=square*, mark size=1.4pt] coordinates {{{ran}}};
    \\addlegendentry{{95th percentile of random data}}
  \\end{{axis}}
\\end{{tikzpicture}}
\\\\[2pt]
{{\\footnotesize \\ref{{leg:scree}}}}
""")
print("\nwrote fig_scree.tex")
