"""Exact 0/1 knapsack solver. Python 3.13, standard library only.

Reads one batch from /input/<id>.in (the only file in /input), writes the
answers to /output/<id>.out. Input: T, then per case N and W, then N lines
of weight and value. One exact optimal total value per case.

Per case the solver picks the cheapest exact method the case's bounds
allow: all-fit sum, DP over capacities, DP over values, or
meet-in-the-middle (n <= 30). A same-weight grouping trims the weight DP
when many items share a weight and the capacity is small.
"""

import os
from bisect import bisect_right

INF = 1 << 62


def _weight_dp(items, W):
    # dp[c] = best value with capacity at most c (values >= 0, so dp is
    # non-decreasing). Updated in place, segment by segment, reading only
    # the previous row's values via the slice on the right-hand side.
    dp = [0] * (W + 1)
    for w, v in items:
        hi = W - w
        dp[w:] = [a if a >= b else b
                  for a, b in zip(dp[w:], (x + v for x in dp[:hi + 1]))]
    return dp[W]


def _value_dp(items, W, total_v):
    # dp[v] = minimum weight achieving total value v.
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        hi = total_v - v
        dp[v:] = [a if a <= b else b
                  for a, b in zip(dp[v:], (x + w for x in dp[:hi + 1]))]
    best = 0
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            best = val
            break
    return best


def _subsets(items, W):
    # All (weight, value) pairs of subsets with weight <= W.
    subs = [(0, 0)]
    for w, v in items:
        # Materialise first: extending while iterating the same list would
        # revisit the new pairs and let one item be taken twice.
        add = [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
        subs.extend(add)
    return subs


def _frontier(pairs):
    # Dominance-free frontier: sort by weight, keep only pairs whose value
    # beats every lighter pair (values strictly increasing).
    pairs.sort()
    fw = []
    fv = []
    best = -1
    for w, v in pairs:
        if v > best:
            best = v
            fw.append(w)
            fv.append(v)
    return fw, fv


def _mitm(items, W):
    n = len(items)
    half = n // 2
    lw, lv = _frontier(_subsets(items[:half], W))
    rw, rv = _frontier(_subsets(items[half:], W))
    ans = 0
    for w, v in zip(rw, rv):
        rem = W - w
        i = bisect_right(lw, rem) - 1
        if i >= 0:
            tot = v + lv[i]
            if tot > ans:
                ans = tot
    return ans


def solve_case(items, W):
    # items: list of (weight, value), weight >= 1, value >= 0.
    # Drop unusable / useless items: too heavy, or worth nothing.
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    n = len(usable)
    cost_w = n * (W + 1)
    cost_v = n * (total_v + 1)
    if n <= 30 and cost_w > 2000000 and cost_v > 2000000:
        return _mitm(usable, W)
    if cost_w <= cost_v:
        # Same-weight grouping: at most W // w items of weight w can ever
        # be taken together, so keep only the best-valued ones per weight.
        if W <= 10000 and n > W:
            by_w = {}
            for w, v in usable:
                by_w.setdefault(w, []).append(v)
            trimmed = []
            for w, vals in by_w.items():
                vals.sort(reverse=True)
                k = W // w
                trimmed.extend((w, v) for v in vals[:k])
            usable = trimmed
            n = len(usable)
        return _weight_dp(usable, W)
    return _value_dp(usable, W, total_v)


def main():
    # The harness mounts the case at /input and /output in a container;
    # under the process driver those mounts arrive as env vars pointing at
    # host directories (MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR). Either
    # way the vars hold the real paths, so prefer them.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    if names:
        in_path = os.path.join(in_dir, names[0])
        stem = names[0].rsplit(".", 1)[0] if "." in names[0] else names[0]
        with open(in_path, "rb") as f:
            data = f.read()
        out_path = os.path.join(out_dir, stem + ".out")
    else:
        # Fallback for local testing: read stdin, write stdout.
        import sys
        data = sys.stdin.buffer.read()
        out_path = None
    nums = list(map(int, data.split()))
    if not nums:
        answers = []
    else:
        pos = 0
        t = nums[0]
        pos = 1
        answers = []
        for _ in range(t):
            n = nums[pos]
            W = nums[pos + 1]
            pos += 2
            items = []
            for _ in range(n):
                items.append((nums[pos], nums[pos + 1]))
                pos += 2
            answers.append(str(solve_case(items, W)))
    out = ("\n".join(answers) + ("\n" if answers else "")).encode()
    if out_path is not None:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "wb") as f:
            f.write(out)
    else:
        import sys
        sys.stdout.buffer.write(out)


if __name__ == "__main__":
    main()
