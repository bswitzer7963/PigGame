# Runs the hold-at-N tournament for all three targets and saves data/hold_results.json,
# which the Present slides draw. Same method as tournament.py.
#   python3 hold_results.py
import json, os
from multiprocessing import Pool
import tournament as t

HERE = os.path.dirname(os.path.abspath(__file__))
RANGES = {30: (10, 30), 50: (10, 50), 100: (10, 40)}
GAMES = 20000


def run(target, lo, hi):
    vals = list(range(lo, hi + 1))
    jobs = [(x, y, GAMES, target, 7 * 100003 + x * 211 + y) for i, x in enumerate(vals) for y in vals[i + 1:]]
    tot = {v: 0.0 for v in vals}
    with Pool() as pool:
        for x, y, r in pool.imap_unordered(t.pair, jobs):
            tot[x] += r
            tot[y] += 1 - r
    return {str(v): round(100 * tot[v] / (len(vals) - 1), 1) for v in vals}


if __name__ == "__main__":
    out = {"games_per_pair": GAMES, "results": {}}
    for target, (lo, hi) in RANGES.items():
        out["results"][str(target)] = run(target, lo, hi)
        print("done", target, flush=True)
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "data", "hold_results.json"), "w"))
