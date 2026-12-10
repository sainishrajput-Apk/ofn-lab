// JavaScript port of ofnlab/model.py (same formulas, same names in camelCase).
export const encounterRate = (rangeM, density, speed) => 2 * rangeM * density * speed;

export const detectionProbability = (duty, pRx, dwell, tAdv) =>
  1 - Math.pow(1 - duty * pRx, dwell / tAdv);

export const reportRate = (encounters, pDetect, pOnline) =>
  encounters * pDetect * pOnline;

export const meanTime = (rate) => 1 / rate;
export const medianTime = (rate) => Math.log(2) / rate;
export const pFound = (rate, t) => 1 - Math.exp(-rate * t);

// Day/night: 1 - exp(-integral of rateAt(s) from 0 to t), midpoint rule.
export function pFoundVarying(rateAt, t, steps = 1000) {
  const h = t / steps;
  let sum = 0;
  for (let i = 0; i < steps; i++) sum += rateAt((i + 0.5) * h);
  return 1 - Math.exp(-sum * h);
}

// ASSUMPTION (our simple model, not Apple's).
export const linkablePairs = (tags, q) => (tags * (tags - 1)) / 2 * q * q;
