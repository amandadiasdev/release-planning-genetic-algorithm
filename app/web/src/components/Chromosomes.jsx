// Os cromossomos de uma geração: cada plano é uma fileira de genes, 1 em
// verde cheio e 0 vazado. As fileiras são os primeiros planos de cada geração,
// não o mesmo indivíduo ao longo do tempo: os filhos vêm de torneio e cruzamento
// (Q48, Q51).

function Gene({ on, size }) {
  return <span className={`gene ${on ? 'on' : 'off'}`} style={{ width: size, height: size }} />
}

export default function Chromosomes({ sample, generation }) {
  const n = sample[0]?.length ?? 0
  const size = Math.max(3, Math.min(16, Math.floor(560 / Math.max(n, 1)) - 2))

  return (
    <div className="chromosomes" aria-label={`Amostra de cromossomos da geração ${generation}`}>
      {sample.map((bits, row) => (
        <div className="chromosome" key={row}>
          <span className="chromosome-id mono">#{row + 1}</span>
          <div className="genes" style={{ gap: size > 6 ? 3 : 1 }}>
            {[...bits].map((bit, i) => (
              <Gene key={i} on={bit === '1'} size={size} />
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}
