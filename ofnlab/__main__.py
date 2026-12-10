import argparse
import statistics
import time

from .sim import Config, run_many


def main():
    p = argparse.ArgumentParser(prog="ofnlab", description="OFN-Lab Stage 1 simulator")
    d = Config()
    p.add_argument("--runs", type=int, default=200)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--finders", type=int, default=d.finders)
    p.add_argument("--size", type=float, default=d.size, help="city side (m)")
    p.add_argument("--range", dest="range_m", type=float, default=d.range_m, help="Bluetooth range (m)")
    p.add_argument("--speed", type=float, default=d.speed, help="walking speed (m/s)")
    p.add_argument("--max-hours", type=float, default=d.max_time / 3600)
    a = p.parse_args()

    cfg = Config(size=a.size, finders=a.finders, range_m=a.range_m,
                 speed=a.speed, max_time=a.max_hours * 3600)
    start = time.time()
    res = run_many(cfg, a.runs, a.seed)
    found = [r for r in res if r is not None]

    print(f"Runs: {a.runs}  Finders: {cfg.finders}  City: {cfg.size:.0f}m x {cfg.size:.0f}m  Range: {cfg.range_m}m")
    print(f"Found in {len(found)}/{a.runs} runs (rest not found within {a.max_hours} h)")
    if found:
        print(f"Average time to find: {statistics.mean(found) / 60:.1f} min")
        print(f"Median time to find:  {statistics.median(found) / 60:.1f} min")
    print(f"(took {time.time() - start:.1f} s)")


main()
