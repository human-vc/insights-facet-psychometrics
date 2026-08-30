import csv
import itertools
import numpy as np
from scipy.stats import norm, multivariate_normal as mvn
from scipy.optimize import minimize_scalar

LEVELS = [str(i) for i in range(1, 7)]


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def facets(rows, prefix="user_"):
    ids = sorted({r["facet_id"] for r in rows if r["facet_id"].startswith(prefix)})
    return [f for f in ids
            if any(r["facet_id"] == f and r["cluster_name"] in LEVELS for r in rows)]


def joint(rows, a, b):
    M = np.zeros((6, 6))
    for r in rows:
        if r["facet_id"] == a and r["cluster_name"] in LEVELS:
            i = int(r["cluster_name"]) - 1
            for j in range(1, 7):
                v = r.get(f"{b}:{j}_num_records", "")
                M[i, j - 1] = float(v) if v not in ("", None) else 0.0
    return M


def counts(rows, f):
    return {r["cluster_name"]: float(r["num_records"])
            for r in rows if r["facet_id"] == f}


def na_rate(rows, f):
    c = counts(rows, f)
    return 100.0 * c.get("not_applicable", 0.0) / sum(c.values())


def _cuts(p):
    c = np.clip(np.cumsum(p)[:-1], 1e-9, 1 - 1e-9)
    return np.concatenate([[-np.inf], norm.ppf(c), [np.inf]])


def _bvn(h, k, r):
    if np.isinf(h) or np.isinf(k):
        if h == -np.inf or k == -np.inf:
            return 0.0
        if h == np.inf and k == np.inf:
            return 1.0
        return norm.cdf(k) if h == np.inf else norm.cdf(h)
    return float(mvn.cdf([h, k], mean=[0, 0], cov=[[1, r], [r, 1]]))


def polychoric(M, min_n=50):
    n = M.sum()
    if n < min_n:
        return np.nan
    a, b = _cuts(M.sum(1) / n), _cuts(M.sum(0) / n)

    def nll(r):
        C = {(i, j): _bvn(a[i], b[j], float(np.clip(r, -0.995, 0.995)))
             for i in range(7) for j in range(7)}
        return -sum(M[i, j] * np.log(max(
            C[(i + 1, j + 1)] - C[(i, j + 1)] - C[(i + 1, j)] + C[(i, j)], 1e-12))
            for i in range(6) for j in range(6) if M[i, j] > 0)

    return minimize_scalar(nll, bounds=(-0.95, 0.95), method="bounded",
                           options={"xatol": 1e-3}).x


def matrix(rows, fs):
    k = len(fs)
    P, N = np.eye(k), np.zeros((k, k))
    for i, j in itertools.combinations(range(k), 2):
        M = joint(rows, fs[i], fs[j])
        r = polychoric(M)
        P[i, j] = P[j, i] = 0.0 if np.isnan(r) else r
        N[i, j] = N[j, i] = M.sum()
    return P, N


def loadings(P):
    w, v = np.linalg.eigh(P)
    L = v[:, -1] * np.sqrt(max(w[-1], 0.0))
    return -L if L.sum() < 0 else L


def reverse_key(P):
    s = np.where(loadings(P) < 0, -1.0, 1.0)
    return P * np.outer(s, s)


def omega(P):
    L = loadings(P)
    return L.sum() ** 2 / (L.sum() ** 2 + np.sum(np.clip(1 - L ** 2, 0, None)))
