// Hélice de DNA animada, como a da capa dos slides: as fitas giram devagar
// e cada degrau tem as cores dos bits e dos objetivos.
import { useEffect, useState } from 'react'

const RUNG_COLORS = [
  ['var(--orange)', 'var(--green)'],
  ['var(--violet)', 'var(--pink)'],
  ['var(--pink)', 'var(--violet)'],
  ['var(--green)', 'var(--orange)'],
]

function reducedMotion() {
  return window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
}

// Gira a fase da hélice; speed > 1 acelera (usado enquanto o GA roda).
function usePhase(speed) {
  const [phase, setPhase] = useState(0)
  useEffect(() => {
    if (reducedMotion()) return undefined
    let frame
    let last = performance.now()
    const tick = (now) => {
      setPhase((p) => p + ((now - last) / 1000) * 0.9 * speed)
      last = now
      frame = requestAnimationFrame(tick)
    }
    frame = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(frame)
  }, [speed])
  return phase
}

function strand(width, height, amplitude, phase, sign) {
  const points = []
  for (let y = 0; y <= height; y += 6) {
    const x = width / 2 + sign * amplitude * Math.sin(y / 46 + phase)
    points.push(`${x.toFixed(1)},${y}`)
  }
  return `M${points.join(' L')}`
}

export default function Helix({ width = 140, height = 460, speed = 1 }) {
  const phase = usePhase(speed)
  const amplitude = width * 0.36
  const rungs = []
  for (let y = 12, i = 0; y < height; y += 30, i += 1) {
    const offset = amplitude * Math.sin(y / 46 + phase)
    const [left, right] = RUNG_COLORS[i % RUNG_COLORS.length]
    const mid = width / 2
    rungs.push(
      <g key={y} opacity={0.35 + 0.65 * Math.abs(Math.cos(y / 46 + phase))}>
        <line x1={mid - offset} x2={mid} y1={y} y2={y} stroke={left} strokeWidth="3" />
        <line x1={mid} x2={mid + offset} y1={y} y2={y} stroke={right} strokeWidth="3" />
      </g>,
    )
  }
  return (
    <svg
      className="helix"
      viewBox={`0 0 ${width} ${height}`}
      width={width}
      height={height}
      aria-hidden="true"
    >
      <path
        d={strand(width, height, amplitude, phase, 1)}
        fill="none"
        stroke="var(--glow)"
        strokeWidth="12"
        strokeLinecap="round"
      />
      {rungs}
      <path
        d={strand(width, height, amplitude, phase, 1)}
        fill="none"
        stroke="var(--ink)"
        strokeWidth="2.5"
      />
      <path
        d={strand(width, height, amplitude, phase, -1)}
        fill="none"
        stroke="var(--ink)"
        strokeWidth="2.5"
      />
    </svg>
  )
}
