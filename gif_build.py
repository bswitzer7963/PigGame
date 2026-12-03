# Builds the "heatmap forming" GIFs: the tree search is re-run at growing numbers of
# simulations per decision, and each stage becomes one frame next to the exact answer.
#
#   python3 gif_build.py compute      -> runs the searches, saves data/frames_{30,50,100}.json
#   python3 gif_build.py render       -> turns the saved stages into gifs/forming_{30,50,100}.gif
import json, os, sys, time
from multiprocessing import Pool
from build_heatmap import first_hold

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = {30: 2, 50: 3, 100: 6}                      # target: grid step
STAGES = [50, 200, 700, 2500, 6000, 20000]                # simulations per decision


def compute():
    for target, step in PLAN.items():
        path = os.path.join(HERE, "data", f"frames_{target}.json")
        done = json.load(open(path)) if os.path.exists(path) else {"target": target, "step": step, "stages": {}}
        scores = list(range(0, target, step))
        for sims in STAGES:
            if str(sims) in done["stages"]:
                continue
            t0 = time.time()
            jobs = [(i, j, target, sims) for i in scores for j in scores]
            with Pool() as pool:
                flat = pool.map(first_hold, jobs, chunksize=2)
            n = len(scores)
            done["stages"][str(sims)] = [flat[r * n:(r + 1) * n] for r in range(n)]
            json.dump(done, open(path, "w"))
            print(f"target {target} sims {sims}: {time.time() - t0:.0f}s", flush=True)


def render():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    import io
    os.makedirs(os.path.join(HERE, "gifs"), exist_ok=True)
    for target, step in PLAN.items():
        data = json.load(open(os.path.join(HERE, "data", f"frames_{target}.json")))
        exact_full = json.load(open(os.path.join(HERE, "data", f"exact_{target}.json")))["grid"]
        scores = list(range(0, target, step))
        exact = [[exact_full[i][j] for j in scores] for i in scores]
        vmax = {30: 30, 50: 35, 100: 40}[target]

        def draw(grid, ax, title):
            im = ax.imshow([[min(v, vmax) for v in row] for row in grid], origin="lower",
                           cmap="YlOrBr", vmin=1, vmax=vmax,
                           extent=[-step / 2, target - step / 2, -step / 2, target - step / 2])
            ax.set_title(title, fontsize=12)
            ax.set_xlabel("Opponent's score")
            return im

        frames = []
        for sims in STAGES:
            if str(sims) not in data["stages"]:
                continue
            fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.8), dpi=90)
            im = draw(data["stages"][str(sims)], axes[0], f"Tree search, {sims:,} sims per decision")
            draw(exact, axes[1], "Exact solution")
            axes[0].set_ylabel("Your score")
            fig.suptitle(f"Hold once your turn total reaches...  (target {target})", fontsize=13)
            fig.colorbar(im, ax=axes, shrink=0.85, label=f"turn total (capped at {vmax})")
            buf = io.BytesIO(); fig.savefig(buf, format="png"); plt.close(fig)
            frames.append(Image.open(io.BytesIO(buf.getvalue())).convert("P", palette=Image.ADAPTIVE))
        durations = [700] * (len(frames) - 1) + [1000]
        out = os.path.join(HERE, "gifs", f"forming_{target}.gif")
        frames[0].save(out, save_all=True, append_images=frames[1:], duration=durations, loop=0)
        print("wrote", out)


if __name__ == "__main__":
    {"compute": compute, "render": render}[sys.argv[1]]()
