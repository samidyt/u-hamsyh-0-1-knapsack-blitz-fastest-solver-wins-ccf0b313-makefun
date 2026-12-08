# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/samidyt/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-makefun/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/samidyt/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-makefun/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for the [make.fun](https://make.fun) bounty
[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313):
an exact 0/1 knapsack solver in Python 3.13, standard library only.

## The entry

- `main.py` — reads the batch from `/input/<id>.in` (or the
  `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` env vars the process driver
  sets) and writes one exact optimal value per case to `/output/<id>.out`.

## Approach

Per case, the solver drops items heavier than `W` or worth 0, returns the
sum when every usable item fits, then picks the cheapest exact method the
case's bounds allow:

- **DP over capacities** — list-comprehension rows updated in place, with a
  same-weight grouping trim (at most `W // w` items of weight `w` can ever
  be taken together) when the capacity is small and items are many.
- **DP over values** — `dp[v]` = minimum weight achieving total value `v`,
  same in-place comprehension form.
- **Meet-in-the-middle** — for `n <= 30` when both DPs would exceed
  2,000,000 cells: subset lists pruned to dominance-free frontiers,
  combined with binary search.

Every answer is the exact optimal integer; no heuristics anywhere.

## Verification

- Kit `grade-local` (process driver): **4/4 cases, 100/100 points**
  (`result_sha256 dbd8ae2a5008ec79177ddac9d5e7c8c42123ab1bf06eea887f4b97dcb923dd84`).
  Note: graded locally under Python 3.12 via a `python3.13` shim (no 3.13
  binary and no Docker on this machine), so the hash will not equal the
  server's; correctness is what it proves.
- 400 random cases (small brute-force + an independent sparse-frontier
  oracle for the `n = 20..30` meet-in-the-middle and tiny-value cases):
  **all pass**.
- Local benchmarks (Python 3.12, shared CPU; the grader runs ~4–5x slower):
  1,500 small cases ~0.05 s; 15,000 all-fit items ~0.06 s; N=20,000 W=4,000
  ~0.09 s; N=20,000 W=60 ~0.05 s; N=150 W=8,000 ~0.11 s; N=500 tiny values
  ~0.10 s; MITM n=30 ~0.03 s; 20 practice-like cases ~0.11 s — all well
  inside the 1.0–1.6 s per-case caps.
