'use client'

import { useState } from 'react'

type Message = { role: 'player' | 'narrator'; text: string }

type Props = {
  messages: Message[]
  onSend: (text: string) => Promise<void>
  suggested: string[]
}

export default function Chat({ messages, onSend, suggested }: Props) {
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)

  async function handleSend(value: string) {
    if (!value.trim()) return
    setBusy(true)
    await onSend(value)
    setText('')
    setBusy(false)
  }

  return (
    <div className="chat">
      <div className="transcript">
        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role}`}>
            <strong>{m.role === 'player' ? 'You' : 'Narrator'}:</strong> {m.text}
          </div>
        ))}
      </div>
      <div className="suggested">
        {suggested.map((s) => (
          <button key={s} onClick={() => handleSend(s)} disabled={busy}>
            {s}
          </button>
        ))}
      </div>
      <div className="inputRow">
        <input
          placeholder="What do you do?"
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSend(text)}
          disabled={busy}
        />
        <button onClick={() => handleSend(text)} disabled={busy}>
          Send
        </button>
      </div>
      <style jsx>{`
        .chat { display: flex; flex-direction: column; height: 100%; gap: 12px; }
        .transcript { flex: 1; overflow: auto; padding: 12px; border: 1px solid #d9cbb5; background: var(--panel); }
        .msg { margin-bottom: 8px; }
        .msg.player { color: #1f3b64; }
        .msg.narrator { color: #2b2b2b; }
        .inputRow { display: flex; gap: 8px; }
        input { flex: 1; padding: 10px; border: 1px solid #c9b9a3; background: #fff; }
        button { padding: 8px 12px; background: var(--accent); color: white; border: none; cursor: pointer; }
        .suggested { display: flex; gap: 8px; flex-wrap: wrap; }
      `}</style>
    </div>
  )
}
