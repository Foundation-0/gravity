"""EMPIRICAL-FIT. Cross-validation on committed summary data, standard library only."""
import argparse
import hashlib
import json
import math
import runpy
from fractions import Fraction
from itertools import combinations
from operator import itemgetter
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
W3 = "wave3_empirical_audit.py"
W7 = "wave7_group_cluster_threshold_audit.py"
R3 = "results/wave3_empirical_certificates.json"
R7 = "results/wave7_group_cluster_certificates.json"
R10 = "results/wave10_covariant_jeans_certificates.json"
EVIDENCE = "acceleration-evolution/evidence.json"
PREDICTIONS = "acceleration-evolution/results.json"
SOURCES = [W3, W7, R3, R7, R10, EVIDENCE, PREDICTIONS, "verify_all.py",
           "wave9_scale_convergence_audit.py", "research/aest-response-gate-20261112/sources.json"]
METHODS = ("wls", "huber", "chords")
CLIP = 1.345


def read(path):
    return json.loads((ROOT / path).read_text(), parse_float=Fraction)


def inputs():
    # The certificates summarise these tables. Only the source scripts contain the rows.
    bins = runpy.run_path(str(ROOT / W3))["SPARC_RAR_BINS"]
    catalog = runpy.run_path(str(ROOT / W7))["build_catalog"]()
    n = read(R3)["fit_1_sparc_rar_14_bins"]
    if len(bins) != n["n_bins_fitted"] or sum(r[3] for r in bins) != n["n_rotation_points_summarized"]:
        raise ValueError("SPARC sample mismatch")
    if len(catalog) != read(R7)["dataset_counts"]["total_systems"]:
        raise ValueError("catalogue size mismatch")
    rar = [dict(id=str(x), group=str(x), source="SPARC", x=x, y=y,
                sigma=sd / math.sqrt(count), sd=sd, count=count)
           for x, y, sd, count in bins]
    aliases = {"NGC4125g": "NGC4125", "NGC4125_X": "NGC4125",
               "NGC5044*": "NGC5044", "NGC5044_X": "NGC5044"}
    groups = [dict(id=r["name"], group=aliases.get(r["name"], r["name"]), source=r["cat"],
                   x=math.log10(r["sig"]), y=r["logR"], sig_kms=r["sig"],
                   sigma=math.hypot(r["sy"], r["cov"] * r["sx"]))
              for r in catalog]
    return rar, groups


def chords(x, y):
    """Theil–Sen derivative and median intercept of the affine jet."""
    slopes = [(y[j] - y[i]) / (x[j] - x[i])
              for i, j in combinations(range(len(x)), 2) if x[i] != x[j]]
    if not slopes:
        raise ValueError("no nonvertical chord")
    b = median(slopes)
    return median(v - b * u for u, v in zip(x, y)), b


def line(rows, method):
    x, y, sigma = zip(*(itemgetter("x", "y", "sigma")(r) for r in rows))
    if method == "chords":
        return chords(x, y)
    base = [s**-2 for s in sigma]
    w = base
    old = None
    for _ in range(1000):
        sw = math.fsum(w)
        mx = math.fsum(u * p for u, p in zip(x, w)) / sw
        my = math.fsum(v * p for v, p in zip(y, w)) / sw
        den = math.fsum(p * (u - mx)**2 for p, u in zip(w, x))
        if not den:
            raise ValueError("singular design")
        b = math.fsum(p * (u - mx) * (v - my) for p, u, v in zip(w, x, y)) / den
        a = my - b * mx
        if method == "wls" or (old and math.dist(old, (a, b)) < 1e-10):
            return a, b
        old = a, b
        w = [p * CLIP / max(CLIP, abs(v - a - b * u) / s)
             for p, u, v, s in zip(base, x, y, sigma)]
    raise ArithmeticError("Huber IRLS did not converge")


def rho(t):
    return t*t if abs(t) <= CLIP else CLIP * (2 * abs(t) - CLIP)


def rar_predict(model, x, a):
    """Log accelerations in SI. a is log10(a0)."""
    q = 10**(a - x)
    if model == "mls":
        return x - math.log10(-math.expm1(-1 / math.sqrt(q)))
    if model in ("simple", "superfluid"):
        return x + math.log10(0.5 + math.sqrt(0.25 + q))
    if model == "standard":
        return x + 0.5 * math.log10(0.5 + math.sqrt(0.25 + q*q))
    raise ValueError(model)


def inverse_scale(model, row):
    x, y = row["x"], row["y"]
    # If y <= x, the likelihood-free inverse falls on the a0 -> 0 boundary.
    if y <= x:
        return -math.inf
    r = 10**(y - x)
    if model == "mls":
        return x - 2 * math.log10(-math.log1p(-1/r))
    if model in ("simple", "superfluid"):
        return x + math.log10(r * (r - 1))
    if model == "standard":
        return x + math.log10(r * math.sqrt(r*r - 1))
    raise ValueError(model)


def scale(rows, model, method):
    if method == "chords":
        result = median(inverse_scale(model, r) for r in rows)
        if not math.isfinite(result):
            raise ValueError("scale unidentifiable at median")
        return result

    def loss(a):
        residuals = [(r["y"] - rar_predict(model, r["x"], a)) / r["sigma"] for r in rows]
        return math.fsum(t*t for t in residuals) if method == "wls" else math.fsum(map(rho, residuals))

    # Initialise from a broad scan, then project Gauss–Newton updates back
    # onto the same range. Keep all starting points independent of other folds.
    a = min((i/10 for i in range(-120, -79)), key=loss)
    lower, upper = -12, -8
    for _ in range(1000):
        numerator, denominator = [], []
        for r in rows:
            x = r["x"]
            residual = r["y"] - rar_predict(model, x, a)
            q = 10**(a - x)
            if model == "mls":
                u = 1 / math.sqrt(q)
                slope = 0.5*u / math.expm1(u)
            else:
                h = math.sqrt(0.25 + (q*q if model == "standard" else q))
                slope = (h - 0.5) / (2*h)
            w = r["sigma"]**-2
            if method == "huber":
                w *= CLIP / max(CLIP, abs(residual)/r["sigma"])
            numerator.append(w * residual * slope)
            denominator.append(w * slope**2)
        delta = math.fsum(numerator) / math.fsum(denominator)
        if delta > 0:
            lower = a
        else:
            upper = a
        if abs(delta) < 1e-11 or upper - lower < 1e-11:
            return a
        # A sign change brackets a stationary point. Bisect on overshoot.
        a = a + delta if lower < a + delta < upper else (lower + upper) / 2
    raise ArithmeticError("nonlinear IRLS did not converge")


def folds(rows):
    yield list(range(len(rows))), list(range(len(rows)))  # full fit
    for group in dict.fromkeys(r["group"] for r in rows):
        yield ([i for i, r in enumerate(rows) if r["group"] != group],
               [i for i, r in enumerate(rows) if r["group"] == group])


def evaluate(rows, fit):
    """fit sees training indices only and returns parameters and a prediction function."""
    loo = [None] * len(rows)
    parts = folds(rows)
    train, test = next(parts)
    params, predict = fit(train)
    residual = [r["y"] - predict(i) for i, r in enumerate(rows)]
    offset, slope = chords([r["x"] for r in rows], residual)
    med = median(residual)
    for train, test in parts:
        _, predict = fit(train)
        for i in test:
            loo[i] = predict(i)
    return dict(params=params, k=len(params), loo=loo,
                mae=math.fsum(abs(r["y"] - p) for r, p in zip(rows, loo)) / len(rows),
                chi2=math.fsum((d / r["sigma"])**2 for d, r in zip(residual, rows)),
                residual_jet=dict(intercept=offset, slope=slope, median=med,
                                  mad=median(abs(d - med) for d in residual)))


def power(rows, method):
    def fit(train):
        a, b = line([rows[i] for i in train], method)
        return dict(intercept=a, slope=b), lambda i: a + b*rows[i]["x"]
    return evaluate(rows, fit)


def rar_fit(rows, model, method):
    def fit(train):
        a = scale([rows[i] for i in train], model, method)
        return dict(a0_SI=10**a), lambda i: rar_predict(model, rows[i]["x"], a)
    return evaluate(rows, fit)


def trapped(s, sj):
    """Wave 9 inversion for f_bar = 0.105 at 250 kpc."""
    if s <= sj:
        return 0.0
    dust = (1 - (sj/s)**2) * (1 - 0.105) / 0.105
    gt = 2 * (1000*s)**2 / (250 * 3.085677581491367e19)
    lo, hi = 1e-15, gt
    for _ in range(55):
        mid = (lo + hi) / 2
        if mid * (1 / -math.expm1(-math.sqrt(mid / 1.2e-10)) + dust) < gt:
            lo = mid
        else:
            hi = mid
    gb = (lo + hi) / 2
    return math.log10(gt * -math.expm1(-math.sqrt(gb / 1.2e-10)) / gb)


def group_models(rows):
    w7 = runpy.run_path(str(ROOT / W7))
    sig = [r["sig_kms"] for r in rows]
    yield "hill", [
        (dict(crit=sc, half=sh, saturation=sat/10),
         [w7["pred_cap"](s, sc, sh, sat/10) for s in sig])
        for sc in range(150, 351, 25) for sh in range(40, 321, 40) for sat in range(26, 47, 2)]
    yield "thomas_fermi", [
        (dict(amp=j/20), [w7["pred_tf"](s, w7["SIGMA_CRIT_W6_KMS"], j/20) for s in sig])
        for j in range(1, 160)]
    yield "trapped_dust", [(dict(jeans_kms=sj), [trapped(s, sj) for s in sig])
                           for sj in range(130, 350, 5)]
    sj = float(read(R10)["claim_c26_dark_whim_nonlinear_collapse_scale"]["sigma_star_z0_kms"])
    yield "wave10", [({}, [trapped(s, sj) for s in sig])]
    yield "null", [({}, [0.0] * len(rows))]


def profile(rows, candidates, method):
    # Cache individual losses for fixed candidates. No fitted quantity crosses folds.
    loss = {"wls": lambda t: t*t, "huber": rho, "chords": abs}[method]
    scores = [[loss((r["y"] - p) / r["sigma"]) for r, p in zip(rows, curve)]
              for _, curve in candidates]
    reduce_loss = median if method == "chords" else math.fsum

    def fit(train):
        select = itemgetter(*train)
        best = min(range(len(scores)), key=lambda j: reduce_loss(select(scores[j])))
        params, curve = candidates[best]
        return params, curve.__getitem__
    return evaluate(rows, fit)


def audit(rar, groups):
    fits = {}
    catalogue = {}
    for method in METHODS:
        fits[method] = {model: rar_fit(rar, model, method)
                        for model in ("simple", "standard", "mls", "superfluid")}
        fits[method]["baryonic"] = evaluate(rar, lambda _: ({}, lambda i: rar[i]["x"]))
        fits[method]["power"] = power(rar, method)
        catalogue[method] = {"power": power(groups, method)}
    for model, candidates in group_models(groups):
        for method in METHODS:
            catalogue[method][model] = profile(groups, candidates, method)
    return {"rar": dict(rows=rar, fits=fits), "groups": dict(rows=groups, fits=catalogue)}


def stress(rar):
    """Adversarial shifts of existing bins, no replacement sample."""
    def amplitude(rows, method):
        return 10 ** (scale(rows, "mls", method) + 10)

    def slope(rows, method):
        return line(rows, method)[1]

    def attacks(rows, count):
        if not count:
            yield rows
            return
        for start in range(len(rows) - count + 1):
            for sign_x in (-1, 1):
                for sign_y in (-1, 1):
                    yield [dict(r, x=r["x"] + sign_x*math.log10(2),
                                y=r["y"] + sign_y*math.log10(4))
                           if start <= i < start + count else r for i, r in enumerate(rows)]

    def scan(rows, statistic):
        n = len(rows)
        by_count = {}
        for count in range(math.ceil(n/4) + 1):
            values = {m: [statistic(trial, m) for trial in attacks(rows, count)] for m in METHODS}
            by_count[count] = {m: [min(sample), max(sample)] for m, sample in values.items()}
        result = []
        for pct in (0, 5, 10, 15, 25):
            lo, remainder = divmod(pct*n, 100)
            hi = lo + bool(remainder)
            # Randomised rounding gives the target expected count exactly.
            worst = {}
            for m in METHODS:
                clean = by_count[0][m][0]

                def worst_delta(i):
                    return max(abs(v - clean) for v in by_count[i][m])

                worst[m] = ((100 - remainder)*worst_delta(lo) + remainder*worst_delta(hi)) / 100
            result.append(dict(pct=pct, counts=[lo, hi], upper_probability=remainder/100,
                               worst_mean_abs_change=worst))
        return dict(n=n, extrema_by_count=[by_count[i] for i in by_count], rates=result)

    return {"mls_a0_1e10_SI": scan(rar, amplitude),
            "low_slope": scan([r for r in rar if r["x"] <= -10.4], slope)}


def envelope(a, b, om, lo, hi, tracking):
    """EXACT-Q bracket for the fourth power of minimax multiplicative tolerance."""
    def e2(z):
        return 1 + om*((1 + z)**3 - 1) if tracking else Fraction(1)

    def numerator(z):
        return (a + b*z)**2

    def derivative_sign(z):
        return 2*b*e2(z) - 3*om*(1 + z)**2*(a + b*z)

    if not (0 <= lo < hi and 0 < om < 1 and 0 < b < 2*a):
        raise ValueError("cannot infer monotonicity of the derivative numerator")
    # R=(a+bz)^2/E^(2q). For q=1, R' changes sign at most once (+ to -).
    left, right = numerator(lo) / e2(lo), numerator(hi) / e2(hi)
    minimum, lower = sorted((left, right))
    upper = lower
    if tracking and derivative_sign(lo) > 0 > derivative_sign(hi):
        for _ in range(48):
            mid = (lo + hi) / 2
            if derivative_sign(mid) > 0:
                lo = mid
            else:
                hi = mid
        lower = max(lower, numerator(lo)/e2(hi))
        upper = numerator(hi)/e2(lo)
    return {"factor_fourth_bounds": [str(lower/minimum), str(upper/minimum)],
            "factor": float(upper/minimum)**0.25}


def evolution():
    source, predictions = read(EVIDENCE), read(PREDICTIONS)
    limits = source["primary_source"]["sample_redshift_limits"]
    om = predictions["parameters"]["omega_m"]
    curves = {}
    if [model["q"] for model in predictions["models"]] != [0, 1]:
        raise ValueError("unsupported acceleration model")
    for curve in source["published_linear_curves"]:
        a, b = curve["intercept_m_s2"] * 10**10, curve["slope_m_s2_per_redshift"] * 10**10
        models = {m["label"]: envelope(a, b, om, *limits, m["q"] == 1)
                  for m in predictions["models"]}
        curves[curve["id"]] = dict(group=curve["independence_group"], intercept=str(a),
                                   slope=str(b), models=models)
    return dict(status="Published summaries only. No independent rows for CV or matched null.",
                interval=list(map(str, limits)), curves=curves)


def rounded(obj):
    if isinstance(obj, float):
        return round(obj, 9) or 0.0
    if isinstance(obj, dict):
        return {k: float(format(v, ".9g")) if k == "a0_SI" else rounded(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [rounded(v) for v in obj]
    return obj


def document():
    rar, groups = inputs()
    return rounded(dict(status="EMPIRICAL-FIT", datasets=audit(rar, groups),
                        evolution=evolution(), stress=stress(rar),
                        source_sha256={f: hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
                                       for f in SOURCES}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = HERE / "empirical.json"
    data = json.dumps(document(), indent=2, allow_nan=False) + "\n"
    if args.check:
        if path.read_text() != data:
            parser.exit(1, "empirical.json differs from source-bound regeneration\n")
        print("Verified empirical.json")
    else:
        path.write_text(data)


if __name__ == "__main__":
    main()
