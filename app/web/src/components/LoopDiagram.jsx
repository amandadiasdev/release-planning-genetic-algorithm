// Ilustração do laço de uma geração (passos 3 a 6 da [02]). Enquanto o GA é
// reproduzido, o destaque percorre os passos em sequência.

const BIT = 9

function Strip({ bits, x, y, highlight = [] }) {
  return bits
    .split('')
    .map((b, i) => (
      <rect
        key={i}
        x={x + i * (BIT + 2)}
        y={y}
        width={BIT}
        height={BIT}
        rx="2"
        className={
          highlight.includes(i) ? 'mini-gene flip' : b === '1' ? 'mini-gene on' : 'mini-gene'
        }
      />
    ))
}

const STEPS = [
  {
    title: 'Torneio',
    text: 'Dois planos sorteados; vence quem tem menos dominadores (Q8).',
    art: (
      <>
        <Strip bits="10110" x={6} y={10} />
        <text x="68" y="18" textAnchor="middle" className="mini-text">
          vs
        </text>
        <Strip bits="01001" x={77} y={10} />
        <path d="M32 26 L68 38 L104 26" className="mini-arrow" />
        <Strip bits="10110" x={42} y={44} />
      </>
    ),
  },
  {
    title: 'Cruzamento',
    text: 'Um ponto de corte; cada filho leva o começo de um pai e o fim do outro (Q10).',
    art: (
      <>
        <Strip bits="11100" x={6} y={10} />
        <Strip bits="00011" x={77} y={10} />
        <line x1="38" x2="38" y1="4" y2="60" className="mini-cut" />
        <line x1="109" x2="109" y1="4" y2="60" className="mini-cut" />
        <Strip bits="11111" x={6} y={44} highlight={[3, 4]} />
        <Strip bits="00000" x={77} y={44} highlight={[3, 4]} />
      </>
    ),
  },
  {
    title: 'Mutação',
    text: 'Com 50 % de chance, inverte um único gene sorteado (Q11).',
    art: (
      <>
        <Strip bits="10110" x={42} y={10} />
        <path d="M68 24 V38" className="mini-arrow" />
        <Strip bits="10010" x={42} y={44} highlight={[2]} />
      </>
    ),
  },
  {
    title: 'Reparo',
    text: 'Se estourar as horas, tira requisitos sorteados até caber (Q9, Q12).',
    art: (
      <>
        <rect x="36" y="6" width="64" height="12" rx="6" className="mini-bar over" />
        <path d="M68 22 V36" className="mini-arrow" />
        <rect x="36" y="42" width="44" height="12" rx="6" className="mini-bar" />
        <line x1="88" x2="88" y1="2" y2="60" className="mini-cut" />
        <text x="92" y="58" className="mini-text">
          C
        </text>
      </>
    ),
  },
  {
    title: 'Arquivo',
    text: 'Os filhos substituem os pais; o arquivo guarda quem ninguém domina (Q20, Q21).',
    art: <path d="M16 56 H40 V44 H64 V30 H88 V20 H120 V8" className="mini-front" />,
  },
]

export default function LoopDiagram({ playing }) {
  return (
    <ol className={`loop ${playing ? 'playing' : ''}`} aria-label="Passos de uma geração do GA">
      {STEPS.map((step, i) => (
        <li key={step.title} className="loop-step" style={{ '--i': i }}>
          <svg viewBox="0 0 136 64" aria-hidden="true">
            {step.art}
          </svg>
          <h3>
            <span className="step-number">{i + 1}</span> {step.title}
          </h3>
          <p>{step.text}</p>
        </li>
      ))}
    </ol>
  )
}
