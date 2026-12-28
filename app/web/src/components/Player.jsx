// Controle das gerações: início, anterior, reproduzir/pausar, próxima, fim, o
// controle deslizante de geração e a velocidade em gerações por segundo.
// Atalhos: espaço reproduz ou pausa; setas andam uma geração; Home e End (Q40).
import { useEffect } from 'react'

const MIN_SPEED = 1
const MAX_SPEED = 60

function typing(target) {
  return ['INPUT', 'SELECT', 'TEXTAREA', 'BUTTON'].includes(target.tagName)
}

export default function Player({
  generation,
  last,
  setGeneration,
  playing,
  setPlaying,
  speed,
  setSpeed,
}) {
  // Avança uma geração a cada 1/speed segundos enquanto reproduz.
  useEffect(() => {
    if (!playing) return undefined
    if (generation >= last) {
      setPlaying(false)
      return undefined
    }
    const timer = setTimeout(() => setGeneration(generation + 1), 1000 / speed)
    return () => clearTimeout(timer)
  }, [playing, generation, last, speed, setGeneration, setPlaying])

  const go = (target) => {
    setPlaying(false)
    setGeneration(Math.min(last, Math.max(0, target)))
  }
  const toggle = () => {
    if (!playing && generation >= last) setGeneration(0)
    setPlaying(!playing)
  }

  useEffect(() => {
    const keys = {
      ' ': toggle,
      ArrowLeft: () => go(generation - 1),
      ArrowRight: () => go(generation + 1),
      Home: () => go(0),
      End: () => go(last),
    }
    const onKey = (e) => {
      if (typing(e.target) || !keys[e.key]) return
      e.preventDefault()
      keys[e.key]()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  })

  return (
    <div className="player card">
      <div className="player-buttons" role="group" aria-label="Controle da execução">
        <button type="button" className="icon-button" onClick={() => go(0)} title="Início (Home)">
          <span aria-hidden="true">⏮</span>
          <span className="sr-only">Voltar à geração 0</span>
        </button>
        <button
          type="button"
          className="icon-button"
          onClick={() => go(generation - 1)}
          title="Geração anterior (←)"
        >
          <span aria-hidden="true">‹</span>
          <span className="sr-only">Geração anterior</span>
        </button>
        <button type="button" className="button primary play" onClick={toggle}>
          {playing ? 'Pausar' : generation >= last ? 'Repetir' : 'Reproduzir'}
        </button>
        <button
          type="button"
          className="icon-button"
          onClick={() => go(generation + 1)}
          title="Próxima geração (→)"
        >
          <span aria-hidden="true">›</span>
          <span className="sr-only">Próxima geração</span>
        </button>
        <button type="button" className="icon-button" onClick={() => go(last)} title="Fim (End)">
          <span aria-hidden="true">⏭</span>
          <span className="sr-only">Ir à última geração</span>
        </button>
      </div>
      <label className="slider">
        <span className="slider-label">
          Geração <b className="mono">{generation}</b> de {last}
        </span>
        <input
          type="range"
          min="0"
          max={last}
          value={generation}
          onChange={(e) => go(Number(e.target.value))}
        />
      </label>
      <label className="slider speed">
        <span className="slider-label">
          Velocidade <b className="mono">{speed}</b> gerações/s
        </span>
        <input
          type="range"
          min={MIN_SPEED}
          max={MAX_SPEED}
          value={speed}
          onChange={(e) => setSpeed(Number(e.target.value))}
        />
      </label>
      <p className="player-keys">
        Atalhos: espaço reproduz ou pausa · ← → uma geração · Home e End
      </p>
    </div>
  )
}
