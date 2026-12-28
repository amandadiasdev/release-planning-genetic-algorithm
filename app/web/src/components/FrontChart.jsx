// Gráfico de uma geração: risco no eixo x, satisfação no eixo y. O arquivo é a
// escada verde da fronteira, com anéis vazados; a população são os pontos
// violeta por cima, e a cada geração os filhos aparecem no lugar dos pais (Q21).
// Um ponto violeta dentro de um anel é um plano da população que está na
// fronteira (Q51, Q52). O limite L e o plano escolhido ficam em rosa (Q47).
import { useState } from 'react'

const W = 640
const H = 400
// O topo tem espaço próprio para o rótulo de L, fora da área dos pontos. A
// margem esquerda cabe o título de S e números de 3 dígitos com o texto maior
// das telas estreitas, sem um encostar no outro.
const PAD = { left: 68, right: 18, top: 30, bottom: 44 }

function niceStep(max) {
  const raw = max / 5
  const power = 10 ** Math.floor(Math.log10(raw || 1))
  return [1, 2, 5, 10].map((m) => m * power).find((s) => s >= raw) ?? power
}

function ticks(max) {
  const step = niceStep(max)
  const out = []
  for (let v = 0; v <= max; v += step) out.push(v)
  return out
}

function scales(bounds) {
  const x = (r) => PAD.left + (r / bounds.risk) * (W - PAD.left - PAD.right)
  const y = (s) => H - PAD.bottom - (s / bounds.satisfaction) * (H - PAD.top - PAD.bottom)
  return { x, y }
}

// A fronteira em degraus: anda no risco e sobe na satisfação.
function staircase(archive, x, y) {
  if (!archive.length) return ''
  let d = `M${x(archive[0][1])},${y(archive[0][0])}`
  for (let i = 1; i < archive.length; i += 1) {
    d += ` H${x(archive[i][1])} V${y(archive[i][0])}`
  }
  return d
}

function Axes({ bounds, x, y }) {
  return (
    <g className="axes">
      {ticks(bounds.satisfaction).map((s) => (
        <g key={`s${s}`}>
          <line x1={PAD.left} x2={W - PAD.right} y1={y(s)} y2={y(s)} className="grid" />
          <text x={PAD.left - 8} y={y(s) + 4} textAnchor="end">
            {s}
          </text>
        </g>
      ))}
      {ticks(bounds.risk).map((r) => (
        <text key={`r${r}`} x={x(r)} y={H - PAD.bottom + 18} textAnchor="middle">
          {r}
        </text>
      ))}
      <text x={(W + PAD.left) / 2} y={H - 6} textAnchor="middle" className="axis-title">
        Risco total R
      </text>
      <text
        transform={`translate(14 ${(H - PAD.bottom) / 2}) rotate(-90)`}
        textAnchor="middle"
        className="axis-title"
      >
        Satisfação total S
      </text>
    </g>
  )
}

function Tooltip({ point, x, y }) {
  if (!point) return null
  const [s, r] = point.value
  const left = Math.min(Math.max(x(r) + 10, PAD.left), W - 150)
  const top = Math.min(Math.max(y(s) - 50, 4), H - 50)
  return (
    <g className="tooltip" transform={`translate(${left} ${top})`} pointerEvents="none">
      <rect width="140" height="40" rx="8" />
      <text x="10" y="17">
        {point.kind}
      </text>
      <text x="10" y="32" className="mono">
        S = {s} · R = {r}
      </text>
    </g>
  )
}

export default function FrontChart({
  reference,
  population,
  archive,
  bounds,
  maxRisk,
  choice,
  generation,
  speed,
}) {
  const [hovered, setHovered] = useState(null)
  const { x, y } = scales(bounds)
  // Com muitos planos na fronteira, pontos menores para não se cobrirem.
  const frontRadius = archive.length > 120 ? 4 : archive.length > 60 ? 4.8 : 5.5
  const hover = (kind, value) => ({
    onMouseEnter: () => setHovered({ kind, value }),
    onMouseLeave: () => setHovered(null),
  })

  return (
    <svg
      className="front-chart"
      // O nascimento de cada geração dura menos que o intervalo entre gerações.
      style={{ '--born': `${Math.min(350, 700 / speed)}ms` }}
      viewBox={`0 0 ${W} ${H}`}
      role="img"
      aria-label={`População de ${population.length} planos e fronteira com ${archive.length} planos`}
    >
      <Axes bounds={bounds} x={x} y={y} />
      {maxRisk !== null && maxRisk <= bounds.risk && (
        <g className="limit">
          <line x1={x(maxRisk)} x2={x(maxRisk)} y1={PAD.top} y2={H - PAD.bottom} />
          <text x={x(maxRisk)} y={PAD.top - 10} textAnchor="middle">
            L = {maxRisk}
          </text>
        </g>
      )}
      {/* Referência fixa atrás do arquivo. Ver Q63. */}
      {reference && <path d={staircase(reference, x, y)} className="reference-line" />}
      <path d={staircase(archive, x, y)} className="front-line" />
      {archive.map((p) => (
        <circle
          key={`${p[0]}-${p[1]}`}
          className="front-dot"
          cx={x(p[1])}
          cy={y(p[0])}
          r={frontRadius}
          {...hover('Fronteira (arquivo)', p)}
        />
      ))}
      {population.map((p, i) => (
        <circle
          key={`${generation}-${i}`}
          className="population-dot"
          cx={x(p[1])}
          cy={y(p[0])}
          r={frontRadius * 0.6}
          {...hover('População', p)}
        />
      ))}
      {choice && (
        <circle
          className="choice-ring"
          cx={x(choice.risk)}
          cy={y(choice.satisfaction)}
          r="10"
          {...hover('Plano escolhido', [choice.satisfaction, choice.risk])}
        />
      )}
      <Tooltip point={hovered} x={x} y={y} />
    </svg>
  )
}
