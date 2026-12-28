// Formulário da execução: a instância, os números do GA, a regra de dominância,
// os critérios de parada, a penalidade e o cenário da instância sorteada (Q37,
// Q71, Q80, Q89). Os padrões são os da parametrização da [02]; as faixas são as
// que a API aceita.
import { useEffect, useState } from 'react'
import { fetchInstances } from '../api.js'

const DEFAULTS = {
  instance: 'n020_i0',
  n: 20,
  instance_seed: 1,
  population: 100,
  generations: 200,
  mutation: 0.5,
  seed: 0,
  max_risk: '',
  crossover: 1,
  tournament: 2,
  max_evaluations: '',
  stagnation: '',
  capacity_ratio: 0.5,
  risk_shift: 2,
  penalty: '',
  bound_gap: '',
  dominance: 'weak',
}

// Campos que só valem para a instância sorteada: com uma instância fixa, saem
// da requisição.
const DRAWN_ONLY = { n: '', instance_seed: '', capacity_ratio: '', risk_shift: '' }

function Field({ label, hint, children }) {
  return (
    <label className="field">
      <span className="field-label">{label}</span>
      {children}
      {hint && <span className="field-hint">{hint}</span>}
    </label>
  )
}

export default function RunForm({ onRun, busy }) {
  const [values, setValues] = useState(DEFAULTS)
  const [instances, setInstances] = useState([])
  useEffect(() => {
    fetchInstances()
      .then(setInstances)
      .catch(() => setInstances([]))
  }, [])

  const set = (key) => (e) => setValues({ ...values, [key]: e.target.value })
  const drawn = values.instance === ''
  const submit = (e) => {
    e.preventDefault()
    onRun(drawn ? { ...values, instance: '' } : { ...values, ...DRAWN_ONLY })
  }

  return (
    <form className="run-form card" onSubmit={submit}>
      <p className="eyebrow">Parâmetros</p>
      <Field label="Instância" hint="Uma das 18 dos experimentos, ou uma nova sorteada.">
        <select value={values.instance} onChange={set('instance')}>
          <option value="">sortear uma nova</option>
          {instances.map((name) => (
            <option key={name} value={name}>
              {name}
            </option>
          ))}
        </select>
      </Field>
      {drawn && (
        <div className="field-row">
          <Field label="Requisitos n" hint="2 a 200">
            <input type="number" min="2" max="200" value={values.n} onChange={set('n')} />
          </Field>
          <Field label="Semente da instância">
            <input type="number" value={values.instance_seed} onChange={set('instance_seed')} />
          </Field>
        </div>
      )}
      {drawn && (
        <div className="field-row">
          <Field label="Horas da equipe" hint="Fração de Σe, 0,1 a 0,9">
            <input
              type="number"
              min="0.1"
              max="0.9"
              step="0.05"
              value={values.capacity_ratio}
              onChange={set('capacity_ratio')}
            />
          </Field>
          <Field label="Desvio do risco K" hint="0 a 9: d vai de -K a K">
            <input
              type="number"
              min="0"
              max="9"
              value={values.risk_shift}
              onChange={set('risk_shift')}
            />
          </Field>
        </div>
      )}
      <div className="field-row">
        <Field label="População" hint="2 a 300">
          <input
            type="number"
            min="2"
            max="300"
            value={values.population}
            onChange={set('population')}
          />
        </Field>
        <Field label="Torneio" hint="2 até a população">
          <input
            type="number"
            min="2"
            max={values.population}
            value={values.tournament}
            onChange={set('tournament')}
          />
        </Field>
      </div>
      <div className="field-row">
        <Field label="Taxa de cruzamento" hint="0 a 1">
          <input
            type="number"
            min="0"
            max="1"
            step="0.05"
            value={values.crossover}
            onChange={set('crossover')}
          />
        </Field>
        <Field label="Chance de mutação" hint="0 a 1">
          <input
            type="number"
            min="0"
            max="1"
            step="0.05"
            value={values.mutation}
            onChange={set('mutation')}
          />
        </Field>
      </div>
      <div className="field-row">
        <Field label="Semente da execução">
          <input type="number" value={values.seed} onChange={set('seed')} />
        </Field>
        <Field label="Penalidade λ" hint="Maior que 0; vazio: reparo (Q71)">
          <input
            type="number"
            min="0"
            step="any"
            placeholder="reparo"
            value={values.penalty}
            onChange={set('penalty')}
          />
        </Field>
      </div>
      <Field
        label="Regra de dominância"
        hint="A fraca é a do GA (Q32); a forte serve para comparar as duas (Q60, Q89)."
      >
        <select value={values.dominance} onChange={set('dominance')}>
          <option value="weak">fraca: igual ou melhor nos dois, melhor em um</option>
          <option value="strong">forte: melhor nos dois</option>
        </select>
      </Field>
      <p className="eyebrow">Parada</p>
      <div className="field-row">
        <Field label="Gerações" hint="Máximo, 0 a 500">
          <input
            type="number"
            min="0"
            max="500"
            value={values.generations}
            onChange={set('generations')}
          />
        </Field>
        <Field label="Orçamento de avaliações" hint="Vazio: desligado">
          <input
            type="number"
            min="2"
            max="150300"
            placeholder="desligado"
            value={values.max_evaluations}
            onChange={set('max_evaluations')}
          />
        </Field>
      </div>
      <div className="field-row">
        <Field label="Estagnação" hint="Gerações sem mudança no arquivo; vazio: desligado">
          <input
            type="number"
            min="1"
            max="500"
            placeholder="desligado"
            value={values.stagnation}
            onChange={set('stagnation')}
          />
        </Field>
        <Field label="Perto do limite superior" hint="Fração de 0 a 1; vazio: desligado (Q76)">
          <input
            type="number"
            min="0"
            max="1"
            step="0.01"
            placeholder="desligado"
            value={values.bound_gap}
            onChange={set('bound_gap')}
          />
        </Field>
      </div>
      <Field label="Limite de risco L" hint="Opcional: o gerente aceita risco até L (Q33).">
        <input
          type="number"
          placeholder="sem limite"
          value={values.max_risk}
          onChange={set('max_risk')}
        />
      </Field>
      <button type="submit" className="button primary wide" disabled={busy}>
        {busy ? 'Evoluindo…' : 'Evoluir a população'}
      </button>
    </form>
  )
}
