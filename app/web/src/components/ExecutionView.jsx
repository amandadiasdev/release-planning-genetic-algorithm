// Tela Execução (Q40): o formulário, o laço ilustrado e a evolução geração a
// geração, com a população, a fronteira, uma amostra de cromossomos, o motivo
// da parada (Q80), o registro da execução (Q87, Q88) e o aviso da dominância
// forte (Q89).
import { useMemo, useState } from 'react'
import { runGa } from '../api.js'
import Chromosomes from './Chromosomes.jsx'
import FrontChart from './FrontChart.jsx'
import GrowthChart from './GrowthChart.jsx'
import Helix from './Helix.jsx'
import LoopDiagram from './LoopDiagram.jsx'
import Player from './Player.jsx'
import RunForm from './RunForm.jsx'
import RunLog from './RunLog.jsx'

// Eixos fixos incluem toda a referência, mesmo além do arquivo. Ver Q63.
function boundsOf(history, reference) {
  let satisfaction = 1
  let risk = 1
  for (const h of history) {
    for (const [s, r] of h.population.concat(h.archive)) {
      satisfaction = Math.max(satisfaction, s)
      risk = Math.max(risk, r)
    }
  }
  for (const [s, r] of reference ?? []) {
    satisfaction = Math.max(satisfaction, s)
    risk = Math.max(risk, r)
  }
  return { satisfaction: satisfaction * 1.05, risk: risk * 1.05 }
}

// O nome de cada critério de parada da API, como a tela mostra (Q70, Q80).
const STOP_REASONS = {
  generations: 'limite de gerações',
  evaluations: 'orçamento de avaliações',
  stagnation: 'estagnação',
  bound_gap: 'perto do limite superior',
}

function Stat({ label, value, tone }) {
  return (
    <div className={`stat ${tone ?? ''}`}>
      <span className="stat-label">{label}</span>
      <span className="stat-value">{value}</span>
    </div>
  )
}

// O plano escolhido como lista de requisitos (bit 1), com as somas e o
// cromossomo. Ver Q64.
function ChoiceCard({ result }) {
  const limit = result.params.max_risk
  if (limit === null) {
    return (
      <p className="hint">Informe um limite de risco L para o gerente receber um plano (Q33).</p>
    )
  }
  if (!result.choice) {
    return <p className="hint">Com R ≤ {limit}, nenhum plano da fronteira cabe.</p>
  }
  const { bits, satisfaction, risk, effort } = result.choice
  const selectedRequirements = result.instance.requirements
    .map(([requirementEffort, requirementSatisfaction, requirementRisk], index) => ({
      number: index + 1,
      effort: requirementEffort,
      satisfaction: requirementSatisfaction,
      risk: requirementRisk,
    }))
    .filter((_, index) => bits[index] === '1')
  const totals = selectedRequirements.reduce(
    (sum, requirement) => ({
      effort: sum.effort + requirement.effort,
      satisfaction: sum.satisfaction + requirement.satisfaction,
      risk: sum.risk + requirement.risk,
    }),
    { effort: 0, satisfaction: 0, risk: 0 },
  )
  return (
    <div className="choice-card">
      <p className="eyebrow">Plano escolhido com R ≤ {limit}</p>
      <p className="choice-pair">
        S = {satisfaction} · R = {risk} · {effort} de {result.instance.capacity} h
      </p>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Requisito</th>
              <th>Esforço (h)</th>
              <th>Satisfação</th>
              <th>Risco</th>
            </tr>
          </thead>
          <tbody>
            {selectedRequirements.map((requirement) => (
              <tr key={requirement.number}>
                <td>R{requirement.number}</td>
                <td>{requirement.effort}</td>
                <td>{requirement.satisfaction}</td>
                <td>{requirement.risk}</td>
              </tr>
            ))}
            <tr>
              <th scope="row">Totais</th>
              <td>{totals.effort}</td>
              <td>{totals.satisfaction}</td>
              <td>{totals.risk}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <Chromosomes sample={[bits]} generation={result.history.length - 1} />
    </div>
  )
}

export default function ExecutionView() {
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [generation, setGeneration] = useState(0)
  const [playing, setPlaying] = useState(false)
  const [speed, setSpeed] = useState(12) // gerações por segundo

  const bounds = useMemo(
    () => (result ? boundsOf(result.history, result.reference) : null),
    [result],
  )
  const sizes = useMemo(() => (result ? result.history.map((h) => h.archive.length) : []), [result])

  const run = async (params) => {
    setBusy(true)
    setError('')
    setPlaying(false)
    try {
      const data = await runGa(params)
      setResult(data)
      setGeneration(0)
      setPlaying(true)
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  const last = result ? result.history.length - 1 : 0
  const now = result?.history[generation]
  const isLast = generation === last
  const stop = result?.stop
  const stopText = stop && `geração ${stop.generations_run}: ${STOP_REASONS[stop.reason]}`

  return (
    <div className="execution">
      <aside className="execution-side">
        <RunForm onRun={run} busy={busy} />
        {error && <p className="error">{error}</p>}
      </aside>
      <section className="execution-main">
        {!result && (
          <div className="empty card">
            <Helix width={110} height={260} speed={busy ? 6 : 1} />
            <div>
              <h2>{busy ? 'Evoluindo a população…' : 'Escolha os parâmetros e evolua'}</h2>
              <p>
                O GA roda em Python e guarda cada geração. Depois, a tela reproduz a evolução: os
                pontos violeta são a população, a escada verde é a fronteira do arquivo.
              </p>
            </div>
          </div>
        )}
        {result && now && (
          <>
            <div className="run-header">
              <div>
                <p className="eyebrow">Instância</p>
                <h2>{result.instance.name}</h2>
                <p className="hint">
                  n = {result.instance.n} requisitos · C = {result.instance.capacity} h
                </p>
              </div>
              <div className="stats">
                <Stat label="Geração" value={generation} />
                <Stat
                  label={result.params.dominance === 'strong' ? 'No arquivo' : 'Na fronteira'}
                  value={now.archive.length}
                  tone="green"
                />
                <Stat label="População" value={now.population.length} tone="violet" />
                <Stat label={`Parada · ${result.constraint}`} value={stopText} tone="text" />
              </div>
            </div>
            <Player
              generation={generation}
              last={last}
              setGeneration={setGeneration}
              playing={playing}
              setPlaying={setPlaying}
              speed={speed}
              setSpeed={setSpeed}
            />
            <div className="card chart-card">
              <FrontChart
                reference={result.reference}
                population={now.population}
                archive={now.archive}
                bounds={bounds}
                maxRisk={result.params.max_risk}
                choice={isLast ? result.choice : null}
                generation={generation}
                speed={speed}
              />
              <div className="legend">
                {result.reference && (
                  <span>
                    <i className="swatch reference" /> Referência: fronteira exata (n ≤ 20) ou
                    melhor conhecida
                  </span>
                )}
                <span>
                  <i className="swatch population" /> População
                </span>
                <span>
                  <i className="swatch front" /> Fronteira (arquivo)
                </span>
                {result.params.max_risk !== null && (
                  <span>
                    <i className="swatch limit" /> Limite L e plano escolhido
                  </span>
                )}
              </div>
            </div>
            {/* Com a regra forte, o arquivo guarda empates que a fraca descarta. Ver Q89. */}
            {result.params.dominance === 'strong' && (
              <p className="hint">
                Dominância forte (Q60): um plano só sai do arquivo se outro for melhor nos dois
                objetivos. Os planos que empatam em S ou em R com um ponto da fronteira ficam, então
                o arquivo pode ter pontos fora da referência. Rode de novo com a fraca e a mesma
                semente para comparar.
              </p>
            )}
            {/* A melhor conhecida não é um ótimo comprovado. Ver Q63 e Q24. */}
            {result.reference && result.instance.n >= 50 && (
              <p className="hint">
                Para n ≥ 50, a referência reúne 20 execuções (GA e busca aleatória, Q24). Uma
                execução isolada não necessariamente cobre todos esses pontos. A referência não
                garante o ótimo.
              </p>
            )}
            <div className="card">
              <p className="eyebrow">Planos guardados no arquivo</p>
              <GrowthChart sizes={sizes} generation={generation} />
            </div>
            <div className="card">
              <p className="eyebrow">Cromossomos desta geração (8 primeiros)</p>
              <Chromosomes sample={now.sample} generation={generation} />
              <p className="hint">
                Cada fileira é um plano: gene 1, o requisito entra; gene 0, fica de fora. As
                fileiras não são o mesmo indivíduo de uma geração para a outra.
              </p>
            </div>
            {isLast && (
              <div className="card">
                <ChoiceCard result={result} />
              </div>
            )}
          </>
        )}
        <div className="card">
          <p className="eyebrow">Uma geração, passo a passo</p>
          <LoopDiagram playing={playing} />
        </div>
        {result && now && (
          <div className="card">
            <p className="eyebrow">Registro da execução</p>
            <RunLog result={result} generation={generation} stopText={stopText} />
            <p className="hint">
              O GA já terminou no servidor; o registro é reproduzido junto com o tocador (Q87). Em
              verde, as gerações em que o arquivo mudou: +entraram e -saíram. "Parado" conta as
              gerações seguidas sem mudança (Q70), e "acerto", os pontos da referência que o arquivo
              já tem (Q23, Q88).
            </p>
          </div>
        )}
      </section>
    </div>
  )
}
