"""Confidence-interval methods for paired solved/unsolved outcomes over tasks.

Primary (new): percentile bootstrap over tasks. Resample the N tasks with replacement, compute D = mean(x_i - y_i)
on each resample, take the 2.5th and 97.5th percentiles. Unconditional on the discordant count m.

Superseded: Wilson interval on the discordant split p = b/m, mapped to D = (2p - 1) m / N. This conditions on m.
When b = 0 (or c = 0) every discordant pair goes one way, and the mapped interval's endpoint coincides with
the point estimate. That boundary behaviour is what was flagged; it is a property of conditioning on m, not a data error.
"""
import math
import random


def boot_ci(d, B=20000, seed=0, level=0.95):
    """d: list of per-task paired differences in {-1, 0, 1}. Returns (point, lo, hi) in percentage points."""
    n = len(d)
    point = 100.0 * sum(d) / n
    rng = random.Random(seed)
    stats = []
    for _ in range(B):
        s = 0
        for _ in range(n):
            s += d[rng.randrange(n)]
        stats.append(100.0 * s / n)
    stats.sort()
    a = (1 - level) / 2
    lo = stats[int(math.floor(a * B))]
    hi = stats[min(B - 1, int(math.ceil((1 - a) * B)) - 1)]
    return point, lo, hi


def boot_sd_analytic(d):
    """Analytic bootstrap SD of the resampled mean (in pp): sqrt(mean((d - dbar)^2) / N)."""
    n = len(d)
    dbar = sum(d) / n
    var = sum((x - dbar) ** 2 for x in d) / n
    return 100.0 * math.sqrt(var / n)


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def wilson_mapped(d):
    """Superseded method. Returns (point, lo, hi) in pp."""
    n = len(d)
    b = sum(1 for x in d if x == 1)
    c = sum(1 for x in d if x == -1)
    m = b + c
    point = 100.0 * (b - c) / n
    if m == 0:
        return point, 0.0, 0.0
    plo, phi = wilson(b, m)
    return point, 100.0 * (2 * plo - 1) * m / n, 100.0 * (2 * phi - 1) * m / n
