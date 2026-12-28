// Chamadas à API em Python (app/server.py). O GA roda lá; aqui só se desenha.

async function getJson(path) {
  const response = await fetch(path)
  const body = await response.json()
  if (!response.ok) throw new Error(body.error ?? `erro ${response.status}`)
  return body
}

export const fetchInstances = () => getJson('/api/instances')

export const fetchTables = () => getJson('/api/tables')

// Só manda os campos preenchidos; o servidor usa os padrões da [02] no resto.
export function runGa(params) {
  const query = new URLSearchParams()
  for (const [key, value] of Object.entries(params)) {
    if (value !== '' && value !== null && value !== undefined) query.set(key, value)
  }
  return getJson(`/api/run?${query}`)
}
