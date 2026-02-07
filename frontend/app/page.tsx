'use client'

import { useState } from 'react'
import Chat from '../components/Chat'
import Sidebar from '../components/Sidebar'
import { act, newGame } from '../lib/api'

type Message = { role: 'player' | 'narrator'; text: string }

export default function Page() {
  const [gameId, setGameId] = useState<string | null>(null)
  const [state, setState] = useState<any>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [suggested, setSuggested] = useState<string[]>([])
  const [name, setName] = useState('')
  const [playerClass, setPlayerClass] = useState('Fighter')
  const [busy, setBusy] = useState(false)

  async function handleNewGame() {
    setBusy(true)
    const res = await newGame(name || 'Adventurer', playerClass)
    setGameId(res.game_id)
    setState(res.state)
    setMessages([{ role: 'narrator', text: res.narration.narration }])
    setSuggested(res.narration.suggested_actions || [])
    setBusy(false)
  }

  async function handleSend(text: string) {
    if (!gameId) return
    setMessages((m) => [...m, { role: 'player', text }])
    const res = await act(gameId, text)
    setState(res.state)
    setMessages((m) => [...m, { role: 'narrator', text: res.narration.narration }])
    setSuggested(res.suggested_actions || [])
  }

  return (
    <main className="layout">
      {!gameId && (
        <div className="modal">
          <h1>New Game</h1>
          <label>
            Name
            <input value={name} onChange={(e) => setName(e.target.value)} />
          </label>
          <label>
            Class
            <select value={playerClass} onChange={(e) => setPlayerClass(e.target.value)}>
              <option>Fighter</option>
              <option>Rogue</option>
              <option>Mage</option>
            </select>
          </label>
          <button onClick={handleNewGame} disabled={busy}>Start</button>
        </div>
      )}

      <section className="main">
        <Chat messages={messages} onSend={handleSend} suggested={suggested} />
      </section>
      <Sidebar state={state} />

      <style jsx>{`
        .layout {
          display: grid;
          grid-template-columns: 2fr 1fr;
          gap: 16px;
          height: 100vh;
          padding: 16px;
        }
        .main { min-height: 0; }
        .modal {
          position: fixed;
          inset: 0;
          background: rgba(0,0,0,0.35);
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          gap: 12px;
        }
        .modal label { display: flex; flex-direction: column; gap: 4px; background: var(--panel); padding: 12px; }
        .modal input, .modal select { padding: 8px; }
        .modal button { padding: 10px 14px; background: var(--accent); color: white; border: none; }
        @media (max-width: 900px) {
          .layout { grid-template-columns: 1fr; }
        }
      `}</style>
    </main>
  )
}
