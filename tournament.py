"""Hold-at-N tournament. Usage:
  python3 tournament.py 30            # target 30, hold values 10..30
  python3 tournament.py 100 --lo 10 --hi 40 --games 20000
"""
import argparse, random, math
from multiprocessing import Pool


def play(hold_a, hold_b, first, target):
    scores, hold, p = [0, 0], [hold_a, hold_b], first
    while True:
        t = 0
        while t < hold[p] and scores[p] + t < target:
            r = random.randint(1, 6)
            if r == 1:
                t = 0
                break
            t += r
        scores[p] += t
        if scores[p] >= target:
            return p
        p = 1 - p


def pair(args):
    a, b, games, target, seed = args
    random.seed(seed)
    wins = sum(play(a, b, g % 2, target) == 0 for g in range(games))
    return a, b, wins / games


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("target", type=int)
    ap.add_argument("--lo", type=int, default=10)
    ap.add_argument("--hi", type=int, default=None)
    ap.add_argument("--games", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    hi = a.hi or (a.target if a.target <= 50 else 40)
    vals = list(range(a.lo, hi + 1))
    jobs = [(x, y, a.games, a.target, a.seed * 100003 + x * 211 + y)
            for i, x in enumerate(vals) for y in vals[i + 1:]]
    tot = {v: 0.0 for v in vals}
    rate = {}
    with Pool() as pool:
        for x, y, r in pool.imap_unordered(pair, jobs):
            tot[x] += r; tot[y] += 1 - r; rate[(x, y)] = r
    avg = {v: tot[v] / (len(vals) - 1) for v in vals}
    rank = sorted(vals, key=lambda v: -avg[v])
    print(f"target {a.target}, hold {a.lo}..{hi}, {a.games} games per pair, each side starts half the time")
    print("rank  hold-at  avg win rate vs field")
    for n, v in enumerate(rank[:10], 1):
        print(f"{n:>4}  {v:>7}  {100*avg[v]:6.2f}%")
    for v in (20,):
        if v in avg:
            print(f"hold at {v}: rank {rank.index(v)+1} of {len(vals)}, {100*avg[v]:.2f}%")
    x, y = sorted(rank[:2])
    r = rate[(x, y)]
    se = math.sqrt(r * (1 - r) / a.games)
    print(f"head to head hold {x} vs {y}: {100*r:.1f}% for {x} (+/- {196*se:.1f} pts at 95%)")
