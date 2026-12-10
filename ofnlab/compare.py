"""Compare simulation vs formula. Run: python3 -m ofnlab.compare"""
import argparse
import statistics

from .model import encounter_rate, mean_time
from .sim import Config, run_many


def main():
    p = argparse.ArgumentParser(prog="ofnlab.compare")
    p.add_argument("--runs", type=int, default=100)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--turn-prob", type=float, default=0.05,
                   help="0 = straight-line walkers (matches the formula)")
    p.add_argument("--plot", default="", help="save graph to this .png file")
    a = p.parse_args()

    counts = [10, 25, 50, 100, 200, 400]
    sim_min, formula_min = [], []
    print(f"turn_prob = {a.turn_prob}")
    print(f"{'finders':>8} {'simulation':>12} {'formula':>10} {'sim/formula':>12}")
    for n in counts:
        cfg = Config(finders=n, turn_prob=a.turn_prob, max_time=48 * 3600)
        res = [r for r in run_many(cfg, a.runs, a.seed) if r is not None]
        s = statistics.mean(res) / 60
        rate = encounter_rate(cfg.range_m, n / cfg.size ** 2, cfg.speed)
        f = mean_time(rate) / 60
        sim_min.append(s)
        formula_min.append(f)
        print(f"{n:>8} {s:>10.1f} m {f:>8.1f} m {s / f:>12.2f}")

    if a.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        plt.figure(figsize=(6, 4))
        plt.loglog(counts, sim_min, "o-", label="Simulation")
        plt.loglog(counts, formula_min, "s--", label="Formula 1/(2*r*rho*v)")
        plt.xlabel("Number of finders")
        plt.ylabel("Average time to find (min)")
        plt.title(f"Simulation vs formula (turn_prob={a.turn_prob})")
        plt.legend()
        plt.grid(True, which="both", alpha=0.3)
        plt.tight_layout()
        plt.savefig(a.plot, dpi=150)
        print(f"Saved graph: {a.plot}")


main()
