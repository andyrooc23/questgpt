export const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export async function newGame(name: string, playerClass: string) {
  const res = await fetch(`${API_URL}/new_game`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, player_class: playerClass }),
  })
  if (!res.ok) throw new Error('Failed to create game')
  return res.json()
}

export async function act(gameId: string, text: string) {
  const res = await fetch(`${API_URL}/act`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ game_id: gameId, text }),
  })
  if (!res.ok) throw new Error('Failed to act')
  return res.json()
}

export async function getState(gameId: string) {
  const res = await fetch(`${API_URL}/state/${gameId}`)
  if (!res.ok) throw new Error('Failed to load state')
  return res.json()
}
