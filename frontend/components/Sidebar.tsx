'use client'

type Props = {
  state: any
}

export default function Sidebar({ state }: Props) {
  const player = state?.player || {}
  const quest = state?.quest || {}
  return (
    <aside className="sidebar">
      <h2>Character</h2>
      <div>Name: {player.name}</div>
      <div>Class: {player.class}</div>
      <div>HP: {player.hp}/{player.max_hp}</div>
      <div>STR: {player.str} DEX: {player.dex} INT: {player.int}</div>
      <div>Gold: {player.gold} XP: {player.xp} Lvl: {player.level}</div>

      <h2>Inventory</h2>
      <div>{(player.inventory || []).join(', ') || 'Empty'}</div>

      <h2>Quest</h2>
      <div>Step: {quest.step}</div>
      <div>{quest.notes}</div>

      <style jsx>{`
        .sidebar { border: 1px solid #d9cbb5; background: var(--panel); padding: 12px; }
        h2 { margin: 12px 0 6px; }
      `}</style>
    </aside>
  )
}
