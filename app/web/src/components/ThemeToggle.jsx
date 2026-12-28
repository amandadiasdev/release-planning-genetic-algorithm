// Botão de tema: alterna claro e escuro e lembra a escolha neste navegador (Q50).
import { useEffect, useState } from 'react'

const KEY = 'tp2-theme'

function initialTheme() {
  try {
    const saved = localStorage.getItem(KEY)
    if (saved === 'light' || saved === 'dark') return saved
  } catch {
    // sem armazenamento: segue o sistema
  }
  return window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

export default function ThemeToggle() {
  const [theme, setTheme] = useState(initialTheme)

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    try {
      localStorage.setItem(KEY, theme)
    } catch {
      // a escolha só não fica guardada
    }
  }, [theme])

  const next = theme === 'dark' ? 'light' : 'dark'
  return (
    <button
      type="button"
      className="theme-toggle"
      onClick={() => setTheme(next)}
      aria-label={`Mudar para o tema ${next === 'dark' ? 'escuro' : 'claro'}`}
    >
      <span className={`toggle-track ${theme}`}>
        <span className="toggle-thumb" />
      </span>
      {theme === 'dark' ? 'Escuro' : 'Claro'}
    </button>
  )
}
