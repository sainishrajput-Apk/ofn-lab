# OFN-Lab

An open-source simulation and verification toolkit for crowd-sourced offline
finding networks (the kind of network behind "find my lost tag" features).

It answers two questions:

1. Given finder density, movement, Bluetooth settings and the chance a finder can
   upload a report, how long until a lost tag is found?
2. Does the simulation agree with the closed-form math?

> **Not affiliated with Apple.** Apple's real parameters are not public.
> Every number here is a configurable ASSUMPTION, not a measurement of any
> real system.

Related prior work: OpenHaystack, Heinrich et al. "Who Can Find My Devices?",
ElastiCast, TagComm. OFN-Lab is a small learning and verification toolkit,
not a replacement for any of them.

## What is in the repo

- `ofnlab/sim.py`: Monte Carlo simulator (wrap-around square city, still tag)
- `ofnlab/model.py`: closed-form formulas (see below)
- `ofnlab/compare.py`: simulation vs formula table and graph
- `ofnlab/protocol.py`: toy 15-minute HMAC ID rotation (illustration only)
- `tests/`: 15 Python tests (pytest and hypothesis)
- `dashboard/`: React page with sliders; its JavaScript model has 13 tests
- `scripts/make_golden.py`: regenerates the dashboard's reference values

## The math

    encounter rate = 2 * r * rho * v
    detection p_d  = 1 - (1 - d * p_rx)^(D / T_adv)
    report rate    = encounter rate * p_d * p_online
    P(found by t)  = 1 - exp(-report rate * t)
    mean time      = 1 / report rate
    median time    = ln(2) / report rate
    day/night      = 1 - exp(-integral of report rate over time)
    linkable pairs = n(n-1)/2 * q^2   (our own assumption model)

r is Bluetooth range, rho finders per square metre, v walking speed, d scan
duty, p_rx packet success, D dwell time, T_adv advertising interval and
p_online the chance a finder can upload. The formulas assume straight-line
walkers and a still tag.

## Quick start

Written on macOS with Python 3.14.3, Node v25.9.0 and npm 11.12.1.

    git clone https://github.com/sainishrajput-Apk/ofn-lab.git
    cd ofn-lab
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements-dev.txt

Run one simulation (default: 100 finders, 1000 m x 1000 m city, 10 m range):

    python -m ofnlab --runs 20 --seed 1

Output from the run used to write this README:

    Runs: 20  Finders: 100  City: 1000m x 1000m  Range: 10.0m
    Found in 20/20 runs (rest not found within 6.0 h)
    Average time to find: 7.1 min
    Median time to find:  2.4 min

Run the Python tests (15 passed when this README was written):

    python -m pytest -q

## Does the simulation match the formula?

Reproduce:

    python -m ofnlab.compare --turn-prob 0 --plot compare_straight.png
    python -m ofnlab.compare --plot compare_turning.png

Each point is the mean of 100 runs (seed 42). Runs that do not finish within
48 h are dropped. sim/formula is simulated mean time divided by formula mean
time. The formula column uses p_d = 1 and p_online = 1, matching a simulator
that detects instantly, so only the encounter rate is compared.

**Straight-line walkers** (`--turn-prob 0`, the case the formula describes):

| finders | simulation | formula | sim/formula |
|--------:|-----------:|--------:|------------:|
| 10 | 53.1 min | 59.5 min | 0.89 |
| 25 | 23.6 min | 23.8 min | 0.99 |
| 50 | 11.2 min | 11.9 min | 0.94 |
| 100 | 6.2 min | 6.0 min | 1.04 |
| 200 | 2.6 min | 3.0 min | 0.87 |
| 400 | 1.5 min | 1.5 min | 1.02 |

![Straight walkers: simulation vs formula](compare_straight.png)

**Turning walkers** (`--turn-prob 0.05`, the default):

| finders | simulation | formula | sim/formula |
|--------:|-----------:|--------:|------------:|
| 10 | 89.7 min | 59.5 min | 1.51 |
| 25 | 33.4 min | 23.8 min | 1.40 |
| 50 | 12.7 min | 11.9 min | 1.07 |
| 100 | 9.4 min | 6.0 min | 1.58 |
| 200 | 3.5 min | 3.0 min | 1.18 |
| 400 | 1.3 min | 1.5 min | 0.89 |

![Turning walkers: simulation vs formula](compare_turning.png)

What this shows:

- Straight walkers: sim/formula is close to 1 (0.87 to 1.04). With 100 runs
  per point we cannot say whether the small gaps are noise or real.
- Turning walkers: sim/formula is 0.89 to 1.58 and above 1 at 5 of 6 points,
  so the tag was usually found more slowly than the formula predicts. The
  cause is not proven.

## Dashboard

    cd dashboard
    npm install
    npm run dev     # then open http://localhost:5173
    npm test        # 13 tests for the JavaScript model
    npm run lint

Three sliders (finder density, advertising interval, hour the tag is lost)
drive six result cards and a chart of P(found) over time. The chart's time
axis zooms to about 5 median times (between 10 min and 24 h). The day/night
curve uses an ASSUMED activity profile: night is 10% of peak, peak at 14:00.

Fixed ASSUMPTIONS in the dashboard: range 10 m, speed 1.4 m/s, scan duty 0.5,
packet success 0.8, dwell 5 s, finder online 0.5.

The 13 tests compare the JavaScript formulas with reference values stored in
`dashboard/src/golden.json`. Those values come from the Python model:
running `python scripts/make_golden.py` regenerates the file (it left the
committed file unchanged when tested).

## Limitations (please read)

- Apple's real parameters are not public. All defaults are ASSUMPTIONS.
- The simulator detects a tag instantly when a finder is in range, so the
  detection probability p_d is NOT validated by simulation.
- Walkers move in a wrap-around square city with a still tag. Real streets,
  crowds and moving tags are not modelled.
- Turning walkers are slower than the formula at most points; the cause is
  not proven.
- 100 runs per point and no confidence intervals, so results are noisy.
- `ofnlab/protocol.py` is a toy 15-minute HMAC ID rotation. Its tests check
  that IDs are stable within a period, change at rotation, do not repeat in a
  week and are not shared by two tags. They do NOT prove unlinkability.
- "Linkable pairs" is our own assumption model, not a measured attack.
- The dashboard uses the closed-form model, not the simulator.

## License

MIT, see the LICENSE file.
