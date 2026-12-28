// Tela Resultados (Q40): as tabelas T2 a T5 e os gráficos G1 a G4 gerados por
// experiments/make_report.py, mais a T6 e o G5 de compare_dominance.py (Q61).
// Nada roda aqui; tudo vem de results/.
import { Fragment, useEffect, useState } from 'react'
import { fetchTables } from '../api.js'

// O G5 só existe depois de compare_dominance.py (Q61).
const G5 = 'G5_dominancia.png'

const FIGURES = [
  ['G1_fronteiras_pequenas.png', 'G1. Fronteira exata e GA nas instâncias pequenas (P1)'],
  ['G2_fronteiras_grandes.png', 'G2. Melhor conhecida, GA e busca aleatória nas grandes (P2)'],
  ['G3_tempo.png', 'G3. Tempo médio por execução, em escala log (P4)'],
  ['G4_acerto.png', 'G4. Taxa de acerto das 10 execuções por tamanho (P2, P3)'],
  [G5, 'G5. Fronteira exata e execução mediana de cada regra em n010_i0 (P5)'],
]

function Table({ table }) {
  return (
    <section className="card result-table">
      <p className="eyebrow">{table.id}</p>
      <h3>{table.title}</h3>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              {table.header.map((h) => (
                <th key={h}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {table.rows.map((row) => (
              <tr key={row.join('|')}>
                {row.map((cell, i) => (
                  <td key={i}>{cell}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}

export default function ResultsView() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  useEffect(() => {
    fetchTables()
      .then(setData)
      .catch((e) => setError(e.message))
  }, [])

  return (
    <div className="results">
      <p className="lede">
        Resultados das 18 instâncias, com 10 execuções do GA e 10 da busca aleatória em cada. Média
        ± desvio-padrão (mínimo a máximo), como na Q26.
      </p>
      {error && <p className="error">{error}</p>}
      <div className="figures">
        {FIGURES.filter(([file]) => file !== G5 || data?.dominance_available).map(
          ([file, caption]) => (
            <figure key={file} className="card">
              <img src={`/results/figures/${file}`} alt={caption} loading="lazy" />
              <figcaption>{caption}</figcaption>
            </figure>
          ),
        )}
      </div>
      {data && !data.dominance_available && (
        <p className="hint">
          Experimento das dominâncias incompleto: execute python experiments/compare_dominance.py
          para gerar T6 e G5.
        </p>
      )}
      {data?.tables
        .filter((t) => t.id !== 'T1')
        .map((t) =>
          t.id === 'T6' ? (
            <Fragment key={t.id}>
              <p className="hint">
                Experimento extra (Q61): a T6 e o G5 comparam as duas regras só nas 9 instâncias
                pequenas, as que têm fronteira exata. A regra do GA continua a dominância fraca
                (Q32); a forte existe para comparar as duas, aqui e na tela Execução (Q89).
              </p>
              <Table table={t} />
            </Fragment>
          ) : (
            <Table key={t.id} table={t} />
          ),
        )}
      {data && (
        <p className="hint">
          Medido em {data.environment.processor}, Python {data.environment.python} (Q27).
        </p>
      )}
    </div>
  )
}
