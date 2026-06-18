import { useEffect, useMemo, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import api from '../api'
import UnitHeaderCard from '../components/futuristic/UnitHeaderCard'
import LearnPathNode from '../components/futuristic/LearnPathNode'
import RewardToast from '../components/futuristic/RewardToast'
import InteractiveLesson from '../components/InteractiveLesson'

/**
 * Learn Path — the vertical guided CEFR path (A1 → A2 → B1 …).
 * Structure mirrors the canonical A1 Learn Path Seed. Node bodies are
 * generated on unlock by the backend lesson generator (not yet wired), so
 * this page is the visual/structural scaffold with live states + animations.
 */
const UNITS = [
  {
    id: 'A1-U01', tone: 'lav', eyebrow: 'A1 · Survival Greek', title: 'Start Speaking Greek',
    nodes: [
      { kind: 'pronunciation', caption: 'Alphabet & First Sounds' },
      { kind: 'lesson', caption: 'Greetings & Intros' },
      { kind: 'sentence_builder', caption: 'Name & Origin' },
      { kind: 'conversation_challenge', caption: 'Meeting Someone' },
      { kind: 'checkpoint', caption: 'Unit 1 Checkpoint' },
    ],
  },
  {
    id: 'A1-U02', tone: 'aegean', eyebrow: 'A1 · Survival Greek', title: 'Café and Food',
    nodes: [
      { kind: 'vocabulary', caption: 'Café & Food Words' },
      { kind: 'lesson', caption: 'Ordering at a Café' },
      { kind: 'sentence_builder', caption: 'Accusative Orders' },
      { kind: 'conversation_challenge', caption: 'At the Café' },
      { kind: 'checkpoint', caption: 'Unit 2 Checkpoint' },
    ],
  },
  {
    id: 'A1-U03', tone: 'lav', eyebrow: 'A1 · Survival Greek', title: 'Shopping and Prices',
    nodes: [
      { kind: 'vocabulary', caption: 'Numbers & Prices' },
      { kind: 'lesson', caption: 'Asking Prices & Buying' },
      { kind: 'pronunciation', caption: 'αυ/ευ & Stress' },
      { kind: 'conversation_challenge', caption: 'At the Market' },
      { kind: 'checkpoint', caption: 'Unit 3 Checkpoint' },
    ],
  },
  {
    id: 'A1-U04', tone: 'aegean', eyebrow: 'A1 · Survival Greek', title: 'Directions and Transport',
    nodes: [
      { kind: 'lesson', caption: 'Asking for Directions' },
      { kind: 'sentence_builder', caption: 'Prepositions of Place' },
      { kind: 'pronunciation', caption: 'στρ/μπ Clusters' },
      { kind: 'conversation_challenge', caption: 'Finding Your Way' },
      { kind: 'checkpoint', caption: 'Unit 4 Checkpoint' },
    ],
  },
  {
    id: 'A1-U05', tone: 'lav', eyebrow: 'A1 · Survival Greek', title: 'Daily Life and Family',
    nodes: [
      { kind: 'vocabulary', caption: 'Family & Time' },
      { kind: 'lesson', caption: 'Family & Possessives' },
      { kind: 'sentence_builder', caption: 'Routine & Time' },
      { kind: 'conversation_challenge', caption: 'Your Day & Family' },
      { kind: 'checkpoint', caption: 'Unit 5 Checkpoint' },
    ],
  },
  {
    id: 'A1-U06', tone: 'aegean', eyebrow: 'A1 · Survival Greek', title: 'Review & Survival Challenge',
    nodes: [
      { kind: 'review', caption: 'Grammar & Vocab Review' },
      { kind: 'review', caption: 'Pronunciation Review' },
      { kind: 'conversation_challenge', caption: 'Mixed Survival' },
      { kind: 'boss_challenge', caption: 'A1 Survival Challenge' },
      { kind: 'checkpoint', caption: 'A1 Section Gate' },
    ],
  },
  {
    id: 'A2-U01', tone: 'lav', eyebrow: 'A2 · Everyday Greek', title: 'Daily Routines', locked: true,
    nodes: [
      { kind: 'vocabulary', caption: 'Routine Words' },
      { kind: 'lesson', caption: 'Habits & Sequences' },
      { kind: 'conversation_challenge', caption: 'Your Routine' },
      { kind: 'checkpoint', caption: 'Unit Checkpoint' },
    ],
  },
]

export default function LearnPath() {
  const flat = useMemo(
    () => UNITS.flatMap((u) => u.nodes.map((n, i) => ({ ...n, unitId: u.id, unitLocked: u.locked, key: `${u.id}-${i}` }))),
    [],
  )
  const [progress, setProgress] = useState({})
  const [reward, setReward] = useState(null)
  const [activeNode, setActiveNode] = useState(null)
  const [completing, setCompleting] = useState(false)

  useEffect(() => {
    api.learnProgress().then(setProgress).catch(() => setProgress({}))
  }, [])

  // Linear progression: a node is `current` when every earlier node is done.
  const statuses = useMemo(() => {
    let prevAllDone = true
    const map = {}
    for (const node of flat) {
      const done = progress[node.key]?.status === 'completed'
      let status
      if (node.unitLocked) status = 'locked'
      else if (done) status = 'completed'
      else if (prevAllDone) status = 'current'
      else status = 'locked'
      map[node.key] = status
      prevAllDone = prevAllDone && done && !node.unitLocked
    }
    return map
  }, [flat, progress])

  const completedCount = flat.filter((n) => statuses[n.key] === 'completed').length
  const total = flat.filter((n) => !n.unitLocked).length
  const pct = total ? Math.round((completedCount / total) * 100) : 0

  const openNode = (node) => {
    if (statuses[node.key] === 'locked') return
    setActiveNode(node)
  }

  const completeNode = async (score, wordResults, report) => {
    if (!activeNode) return
    setCompleting(true)
    try {
      await api.completeLearnNode({
        node_key: activeNode.key,
        unit_id: activeNode.unitId,
        kind: activeNode.kind,
        caption: activeNode.caption,
        score,
        word_results: wordResults || [],
        report: report || null,
      })
      setProgress((p) => ({ ...p, [activeNode.key]: { status: 'completed', score } }))
      const isCheckpoint = activeNode.kind === 'checkpoint'
      setReward({
        icon: isCheckpoint ? '⚑' : '✓',
        title: isCheckpoint ? 'Checkpoint cleared!' : `${activeNode.caption} complete`,
        sub: `Scored ${Math.round(score)}% · progress saved`,
      })
      setActiveNode(null)
    } catch {
      /* keep overlay open on failure */
    } finally {
      setCompleting(false)
    }
  }

  let globalIndex = -1

  return (
    <div>
      <div className="dash-head" style={{ marginBottom: '1.25rem' }}>
        <div>
          <div className="fcard-eyebrow" style={{ marginBottom: 2 }}>Learn · guided path</div>
          <h1 className="dash-hello">Your road to fluency</h1>
          <div className="dash-sub">{completedCount} of {total} A1 steps complete · {pct}% of the foundation</div>
        </div>
        <span className="level-chip"><span aria-hidden="true">◆</span> A1 in progress</span>
      </div>

      <div className="learn-wrap">
        {UNITS.map((unit) => (
          <section key={unit.id} aria-label={`${unit.id} ${unit.title}`}>
            <UnitHeaderCard
              eyebrow={`${unit.eyebrow}${unit.locked ? ' · locked' : ''}`}
              title={unit.title}
              tone={unit.tone}
              onGuidebook={() =>
                setReward({ icon: '📖', title: `${unit.title} guidebook`, sub: 'Concept summary & key language' })
              }
            />
            <div className="learn-track">
              {unit.nodes.map((node, i) => {
                globalIndex += 1
                const key = `${unit.id}-${i}`
                const status = statuses[key]
                return (
                  <div key={key} style={{ display: 'contents' }}>
                    {i > 0 && (
                      <span className={`learn-connector${status === 'completed' ? ' filled' : ''}`} aria-hidden="true" />
                    )}
                    <LearnPathNode
                      kind={node.kind}
                      state={status}
                      caption={node.caption}
                      index={i}
                      onClick={() => openNode({ ...node, unitId: unit.id, key, nearCheckpoint: unit.nodes[i + 1]?.kind === 'checkpoint' })}
                    />
                  </div>
                )
              })}
            </div>
          </section>
        ))}
      </div>

      <AnimatePresence>
        {activeNode && (
          <motion.div
            className="lesson-overlay"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.10 }}
          >
            <motion.div
              className="lesson-overlay-panel card"
              initial={{ y: 14, opacity: 0 }}
              animate={{ y: 0, opacity: 1 }}
              exit={{ y: 10, opacity: 0 }}
              transition={{ duration: 0.14, ease: [0.22, 1, 0.36, 1] }}
            >
              <div className="lesson-overlay-head">
                <div>
                  <div className="fcard-eyebrow">{activeNode.unitId} · {activeNode.kind.replace(/_/g, ' ')}</div>
                  <h2 style={{ margin: '2px 0 0' }}>{activeNode.caption}</h2>
                </div>
                <button className="btn btn-ghost btn-sm" onClick={() => setActiveNode(null)}>✕ Close</button>
              </div>
              <InteractiveLesson
                loadExercises={() => api.learnNodeLesson({
                  node_key: activeNode.key,
                  unit_id: activeNode.unitId,
                  kind: activeNode.kind,
                  caption: activeNode.caption,
                  near_checkpoint: activeNode.nearCheckpoint || false,
                })}
                completing={completing}
                onComplete={completeNode}
              />
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      <RewardToast reward={reward} onDone={() => setReward(null)} />
    </div>
  )
}
