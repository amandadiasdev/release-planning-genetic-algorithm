// Interface do TP2: capa no estilo dos slides, as telas Execução e Resultados
// (Q40) e o botão de tema claro e escuro.
import { Activity, useState } from 'react'
import './app.css'
import ExecutionView from './components/ExecutionView.jsx'
import Helix from './components/Helix.jsx'
import ResultsView from './components/ResultsView.jsx'
import ThemeToggle from './components/ThemeToggle.jsx'

const TABS = [
  { id: 'run', label: 'Execução' },
  { id: 'results', label: 'Resultados' },
]

function Genes() {
  // Os quadradinhos soltos da capa: genes 1 cheios e genes 0 vazados.
  const genes = [
    ['on green', 8, 14],
    ['off', 22, 30],
    ['on violet', 4, 52],
    ['off', 18, 70],
    ['on pink', 10, 86],
    ['on orange', 26, 94],
  ]
  return genes.map(([kind, left, top], i) => (
    <span
      key={i}
      className={`float-gene ${kind}`}
      style={{ left: `${left}%`, top: `${top}%`, '--d': `${i * 0.7}s` }}
    />
  ))
}

export default function App() {
  const [tab, setTab] = useState('run')
  return (
    <div className="page">
      <div className="topbar">
        <p className="eyebrow ink">Teoria da Computação · Prof. Dr. Paulo Silas</p>
        <ThemeToggle />
      </div>
      <header className="hero">
        <div className="hero-text">
          <h1>0/1 Knapsack Problem</h1>
          <p className="subtitle">Algoritmo genético com dominância de Pareto</p>
          <p>
            Quais requisitos entram na próxima versão? Mais satisfação dos clientes, menos risco
            técnico, sem passar das horas da equipe.
          </p>
        </div>
        <div className="hero-art">
          <Genes />
          <Helix />
        </div>
      </header>

      <nav className="tabs" aria-label="Telas">
        {TABS.map((t) => (
          <button
            key={t.id}
            type="button"
            className={`tab ${tab === t.id ? 'active' : ''}`}
            aria-current={tab === t.id ? 'page' : undefined}
            onClick={() => setTab(t.id)}
          >
            {t.label}
          </button>
        ))}
      </nav>

      <main>
        {/* Preserva o estado e suspende os efeitos da tela oculta (Q40). */}
        <Activity mode={tab === 'run' ? 'visible' : 'hidden'}>
          <ExecutionView />
        </Activity>
        <Activity mode={tab === 'results' ? 'visible' : 'hidden'}>
          <ResultsView />
        </Activity>
      </main>

      <footer className="footer">
        <span className="footer-mark" aria-hidden="true" />
        <span>Problema da mochila com algoritmo genético</span>
        <span>Amanda, Camilla, Luiza, Milena e Rafaela</span>
      </footer>
    </div>
  )
}
