// Quantos planos o arquivo guarda em cada geração, com a geração atual marcada.
// Mostra a fronteira crescendo enquanto a evolução avança.

const W = 640
const H = 120
const PAD = { left: 40, right: 12, top: 12, bottom: 24 }

export default function GrowthChart({ sizes, generation }) {
  const top = Math.max(...sizes, 1)
  const last = sizes.length - 1
  // Com gerações = 0 só existe a geração 0; a escala usa 1 para não dividir por 0.
  const x = (g) => PAD.left + (g / Math.max(last, 1)) * (W - PAD.left - PAD.right)
  const y = (v) => H - PAD.bottom - (v / top) * (H - PAD.top - PAD.bottom)
  const line = sizes.map((v, g) => `${g ? 'L' : 'M'}${x(g)},${y(v)}`).join(' ')

  return (
    <svg
      className="growth-chart"
      viewBox={`0 0 ${W} ${H}`}
      role="img"
      aria-label={`Tamanho do arquivo por geração; agora ${sizes[generation]} planos`}
    >
      <line x1={PAD.left} x2={W - PAD.right} y1={y(0)} y2={y(0)} className="grid" />
      <line x1={PAD.left} x2={W - PAD.right} y1={y(top)} y2={y(top)} className="grid" />
      <text x={PAD.left - 6} y={y(top) + 4} textAnchor="end" className="axis-label">
        {top}
      </text>
      <text x={PAD.left - 6} y={y(0) + 4} textAnchor="end" className="axis-label">
        0
      </text>
      <path d={line} className="growth-line" />
      <line x1={x(generation)} x2={x(generation)} y1={PAD.top} y2={y(0)} className="growth-now" />
      <circle cx={x(generation)} cy={y(sizes[generation])} r="5" className="growth-dot" />
      {last > 0 && (
        <text x={W - PAD.right} y={H - 4} textAnchor="end" className="axis-label">
          geração {last}
        </text>
      )}
      <text x={PAD.left} y={H - 4} className="axis-label">
        geração 0
      </text>
    </svg>
  )
}
