// Registro da execução como um terminal (Q87, Q88): uma linha por geração,
// montada só com o histórico que a API devolveu, e a parada no fim. As linhas
// aparecem junto com o tocador; o GA já terminou no servidor.
import { useEffect, useMemo, useRef } from 'react'

const pad = (value, width) => String(value).padStart(width)
const pairKey = ([s, r]) => `${s},${r}`

// Quantos pares (S, R) entraram no arquivo e quantos saíram desde a geração
// anterior. Um arquivo do mesmo tamanho pode ter trocado planos (Q88).
function movesOf(archive, previous) {
  const now = new Set(archive.map(pairKey))
  const before = new Set(previous.map(pairKey))
  return {
    entered: [...now].filter((k) => !before.has(k)).length,
    left: [...before].filter((k) => !now.has(k)).length,
  }
}

function widthsOf(history) {
  const digits = (values) => String(Math.max(0, ...values)).length
  return {
    generation: String(history.length - 1).length,
    archive: digits(history.map((h) => h.archive.length)),
    satisfaction: digits(history.flatMap((h) => h.archive.map(([s]) => s))),
  }
}

// Uma linha por geração: o arquivo, quem entrou e saiu, há quantas gerações
// ele não muda (a contagem da estagnação, Q70), o maior S e o acerto (Q23).
function linesOf(history, total) {
  const widths = widthsOf(history)
  let still = 0
  return history.map((entry, i) => {
    const { entered, left } = movesOf(entry.archive, i === 0 ? [] : history[i - 1].archive)
    const changed = entered + left > 0
    still = changed ? 0 : still + 1
    const best = entry.archive.length
      ? `maior S ${pad(Math.max(...entry.archive.map(([s]) => s)), widths.satisfaction)}`
      : 'sem planos válidos'
    const hits =
      (entry.hits ?? null) === null
        ? ''
        : `  acerto ${pad(entry.hits, String(total).length)}/${total}`
    return {
      generation: entry.generation,
      changed,
      text:
        `ger ${pad(entry.generation, widths.generation)}  ` +
        `arquivo ${pad(entry.archive.length, widths.archive)}  ` +
        `+${pad(entered, widths.archive)} -${pad(left, widths.archive)}  ` +
        `parado ${pad(still, widths.generation)}  ${best}${hits}`,
    }
  })
}

// Só entra o que tem valor: um campo vazio (null) está desligado.
const filled = (parts) => parts.filter(([value]) => value !== null).map(([, text]) => text)

// As duas primeiras linhas resumem a execução, como comentários: os números do
// GA e a semente, que a reproduz, e depois a parada. Orçamento, estagnação,
// limite superior, penalidade, L e a dominância forte só aparecem quando ligados
// (Q87, Q89).
function headerOf(result) {
  const p = result.params
  const run = [
    result.instance.name,
    `população ${p.population}`,
    `torneio ${p.tournament}`,
    `cruzamento ${p.crossover}`,
    `mutação ${p.mutation}`,
    `semente ${p.seed}`,
    ...filled([
      [p.dominance === 'strong' ? p.dominance : null, 'dominância forte'],
      [p.penalty, result.constraint],
      [p.max_risk, `L = ${p.max_risk}`],
    ]),
  ]
  const stop = [
    `gerações ${p.generations}`,
    ...filled([
      [p.max_evaluations, `orçamento ${p.max_evaluations?.toLocaleString('pt-BR')} avaliações`],
      [p.stagnation, `estagnação ${p.stagnation}`],
      [p.bound_gap, `perto do limite superior ${p.bound_gap}`],
    ]),
  ]
  return `# ${run.join(' · ')}\n# parada: ${stop.join(' · ')}`
}

export default function RunLog({ result, generation, stopText }) {
  const lines = useMemo(() => linesOf(result.history, result.reference?.length ?? 0), [result])
  const screen = useRef(null)
  const isLast = generation === result.history.length - 1

  // Acompanha a última linha visível, como um terminal.
  useEffect(() => {
    const el = screen.current
    if (el) el.scrollTop = el.scrollHeight
  }, [generation, result])

  return (
    <div className="terminal">
      <div className="terminal-bar" aria-hidden="true">
        <i />
        <i />
        <i />
        <span>ga · {result.instance.name}</span>
      </div>
      <pre
        className="terminal-screen"
        ref={screen}
        role="log"
        aria-live="off"
        aria-label="Registro da execução"
        tabIndex={0}
      >
        <span className="terminal-header">{headerOf(result)}</span>
        {'\n'}
        {lines.slice(0, generation + 1).map((line) => (
          <span key={line.generation} className={line.changed ? 'changed' : 'same'}>
            {line.text}
            {'\n'}
          </span>
        ))}
        {isLast && (
          <span className="terminal-stop">
            ✓ parada na {stopText} · {result.stop.evaluations.toLocaleString('pt-BR')} avaliações
          </span>
        )}
      </pre>
    </div>
  )
}
