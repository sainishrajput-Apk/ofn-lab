import { useState, useMemo } from 'react'
import './App.css'
import {
  encounterRate,
  detectionProbability,
  reportRate,
  medianTime,
  pFound,
  pFoundVarying,
} from './model.js'

// ASSUMPTIONS: Apple's real parameters are not public. These are placeholders.
const A = { rangeM: 10, speed: 1.4, duty: 0.5, pRx: 0.8, dwell: 5, pOnline: 0.5 }

// ASSUMPTION: relative finder activity by hour (night = 10%, daytime peak at 14:00).
const activity = (h) =>
  0.1 + 0.9 * Math.max(0, Math.sin((Math.PI * (h - 6)) / 16))

const fmtTime = (s) => {
  if (!isFinite(s)) return 'never'
  if (s < 90) return s.toFixed(0) + ' s'
  if (s < 5400) return (s / 60).toFixed(1) + ' min'
  return (s / 3600).toFixed(1) + ' h'
}
const pct = (p) => (p * 100).toFixed(1) + '%'
const hh = (h) => String(h).padStart(2, '0') + ':00'

const W = 600, H = 260, L = 44, R = 12, T = 12, B = 32
const sx = (h, span) => L + (h / span) * (W - L - R)
const sy = (p) => T + (1 - p) * (H - T - B)
const poly = (pts, key, span) =>
  pts.map((p) => sx(p.h, span).toFixed(1) + ',' + sy(p[key]).toFixed(1)).join(' ')

export default function App() {
  const [density, setDensity] = useState(20)
  const [tAdv, setTAdv] = useState(2)
  const [hour, setHour] = useState(9)

  const m = useMemo(() => {
    const enc = encounterRate(A.rangeM, density / 1e6, A.speed)
    const pd = detectionProbability(A.duty, A.pRx, A.dwell, tAdv)
    const rate = reportRate(enc, pd, A.pOnline)
    const rateAt = (s) => rate * activity((hour + s / 3600) % 24)
    // Chart span adapts: about 5 median times, between 10 min and 24 h.
    const span = Math.min(24, Math.max(1 / 6, (5 * Math.LN2) / (rate * 3600)))
    const pts = []
    for (let i = 0; i <= 120; i++) {
      const h = (span * i) / 120
      pts.push({
        h,
        flat: pFound(rate, h * 3600),
        dn: pFoundVarying(rateAt, h * 3600, 200),
      })
    }
    const p1h = pFoundVarying(rateAt, 3600, 200)
    const p24h = pFoundVarying(rateAt, 86400, 1000)
    return { enc, pd, rate, pts, span, p1h, p24h }
  }, [density, tAdv, hour])

  return (
    <main>
      <h1>OFN-Lab dashboard</h1>
      <p className="sub">
        How long until a lost tag is found? Closed-form model from ofnlab/model.py.
      </p>

      <section className="controls">
        <label>
          Finder density: <b>{density}</b> per km²
          <input type="range" min="10" max="2000" step="10" value={density}
            onChange={(e) => setDensity(+e.target.value)} />
        </label>
        <label>
          Advertising interval: <b>{tAdv.toFixed(2)}</b> s
          <input type="range" min="0.25" max="4" step="0.25" value={tAdv}
            onChange={(e) => setTAdv(+e.target.value)} />
        </label>
        <label>
          Tag lost at: <b>{hh(hour)}</b>
          <input type="range" min="0" max="23" step="1" value={hour}
            onChange={(e) => setHour(+e.target.value)} />
        </label>
      </section>

      <section className="results">
        <div><span>Encounter rate</span><b>{(m.enc * 3600).toFixed(1)} / h</b></div>
        <div><span>Detection p_d</span><b>{pct(m.pd)}</b></div>
        <div><span>Report rate</span><b>{(m.rate * 3600).toFixed(2)} / h</b></div>
        <div><span>Median time (constant rate)</span><b>{fmtTime(medianTime(m.rate))}</b></div>
        <div><span>P(found in 1 h), day/night</span><b>{pct(m.p1h)}</b></div>
        <div><span>P(found in 24 h), day/night</span><b>{pct(m.p24h)}</b></div>
      </section>

      <svg viewBox={'0 0 ' + W + ' ' + H} className="chart" role="img"
        aria-label="Probability the tag is found over time">
        {[0, 0.5, 1].map((p) => (
          <g key={p}>
            <line x1={L} x2={W - R} y1={sy(p)} y2={sy(p)} className="grid" />
            <text x={L - 6} y={sy(p) + 4} textAnchor="end">{p * 100}%</text>
          </g>
        ))}
        {[0, 0.25, 0.5, 0.75, 1].map((f) => (
          <text key={f} x={sx(f * m.span, m.span)} y={H - 10} textAnchor={f === 1 ? "end" : "middle"}>
            {fmtTime(f * m.span * 3600)}
          </text>
        ))}
        <polyline points={poly(m.pts, 'flat', m.span)} className="flat" />
        <polyline points={poly(m.pts, 'dn', m.span)} className="dn" />
      </svg>
      <p className="legend">
        <span className="k flat" /> Constant rate (peak activity)
        <span className="k dn" /> Day/night (ASSUMPTION: night activity 10%, peak 14:00)
      </p>

      <p className="note">
        Fixed ASSUMPTIONS (Apple's real values are not public): range {A.rangeM} m,
        speed {A.speed} m/s, scan duty {A.duty}, packet success {A.pRx}, dwell {A.dwell} s,
        finder online {A.pOnline}. Model: straight-line walkers, still tag.
      </p>
    </main>
  )
}
