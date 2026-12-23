import { useEffect, useRef, useState } from 'react'
import { sendPrompt, type Reply } from './api.ts'
import { PROMPTS, type Prompt } from './prompts.ts'

type Exchange = { id: number; prompt: Prompt; reply: Reply | { state: 'loading' } }

const MESSAGES = {
  loading: 'Loading an answer…',
  insufficient_evidence:
    'I don’t have enough information in my sources to answer this question.',
  error: 'I couldn’t load an answer. Please try again.',
  invalid_request: 'That question isn’t available. Please choose one of the questions below.',
}

/** What a screen reader hears when the latest reply changes. */
function announcement({ reply }: Exchange): string {
  if (reply.state !== 'answered') return MESSAGES[reply.state]
  const count = reply.citations.length
  return `${reply.answer} ${count} ${count === 1 ? 'source' : 'sources'} linked.`
}

export function App() {
  // One entry per question asked. A retry only replaces the entry's reply, so
  // the user's message can never appear twice.
  const [thread, setThread] = useState<Exchange[]>([])
  const [latestId, setLatestId] = useState<number>()
  const newest = useRef<HTMLLIElement>(null)
  const busy = thread.some((exchange) => exchange.reply.state === 'loading')
  const latest = thread.find((exchange) => exchange.id === latestId)

  async function load(id: number, prompt: Prompt) {
    setLatestId(id)
    const reply = await sendPrompt(prompt.id)
    setThread((current) => current.map((e) => (e.id === id ? { ...e, reply } : e)))
  }

  function ask(prompt: Prompt) {
    if (busy) return
    const id = thread.length
    setThread([...thread, { id, prompt, reply: { state: 'loading' } }])
    void load(id, prompt)
  }

  function retry({ id, prompt }: Exchange) {
    if (busy) return
    setThread(thread.map((e) => (e.id === id ? { ...e, reply: { state: 'loading' } } : e)))
    void load(id, prompt)
  }

  useEffect(() => {
    newest.current?.scrollIntoView({ block: 'start' })
  }, [thread.length])

  return (
    <div className="page">
      <header className="header">
        <div className="header-inner">
          <div className="brand">
            <span className="brand-mark" aria-hidden="true"><Icon name="heart" /></span>
            <span>naari<span className="brand-accent">sakhi</span></span>
          </div>
          <span className="tagline">A gentle space to learn</span>
        </div>
      </header>
      <main className="main">
        {thread.length === 0 ? (
          <div className="welcome">
            <p className="eyebrow"><Icon name="chat" /> A little support, a little clarity</p>
            <h1>How can I help you?</h1>
            <p>
              I'm here to help you explore women's health and wellness. Choose a question to get
              started.
            </p>
          </div>
        ) : (
          <>
            <h1 className="visually-hidden">Your conversation</h1>
            <ol className="thread">
              {thread.map((exchange, index) => (
                <li key={exchange.id} ref={index === thread.length - 1 ? newest : undefined}>
                  <p className="question">
                    <span className="visually-hidden">You asked: </span>
                    {exchange.prompt.question}
                  </p>
                  <ReplyView exchange={exchange} busy={busy} onRetry={() => retry(exchange)} />
                </li>
              ))}
            </ol>
          </>
        )}

        <section className={`prompts ${thread.length === 0 ? 'prompts-home' : ''}`} aria-labelledby="prompts-label">
          <div className="prompts-heading">
            <h2 id="prompts-label">{thread.length === 0 ? 'Explore a topic' : 'Ask another question'}</h2>
            {thread.length === 0 && <span className="question-count">06 questions</span>}
          </div>
          <ul>
            {PROMPTS.map((prompt, index) => (
              <li key={prompt.id}>
                {/* aria-disabled, not disabled, so keyboard focus is not lost while loading */}
                <button
                  type="button"
                  className="chip topic-card"
                  aria-disabled={busy}
                  onClick={() => ask(prompt)}
                >
                  <span className="topic-topline">
                    <span className="topic-icon" aria-hidden="true"><Icon name={['calendar', 'heart', 'flower', 'sun', 'sparkle', 'moon'][index]} /></span>
                    <span className="topic-arrow" aria-hidden="true">↗</span>
                  </span>
                  <span className="topic-name">{['Menstrual cycle tracking', 'Reproductive health', 'Pregnancy', 'Menopause', 'PCOS', "Women's wellness"][index]}</span>
                  <span className="topic-question">{prompt.question}</span>
                </button>
              </li>
            ))}
          </ul>
        </section>
      </main>
      <div role="status" className="visually-hidden">
        {latest && announcement(latest)}
      </div>
    </div>
  )
}

function Icon({ name }: { name: string }) {
  const shared = { width: 20, height: 20, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', strokeWidth: 1.8, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const }
  const paths: Record<string, React.ReactNode> = {
    heart: <path d="M20.8 8.8c0 5.4-8.8 10-8.8 10s-8.8-4.6-8.8-10a4.7 4.7 0 0 1 8.8-2.2 4.7 4.7 0 0 1 8.8 2.2Z" />,
    chat: <><path d="M20 11.5a7.5 7.5 0 0 1-8 7.5 8.5 8.5 0 0 1-3.5-.8L4 20l1.3-3.7A7.3 7.3 0 0 1 4 12a7.5 7.5 0 0 1 8-7.5 7.5 7.5 0 0 1 8 7Z"/><path d="M9 12h.01M12 12h.01M15 12h.01"/></>,
    calendar: <><rect x="4" y="5" width="16" height="16" rx="2"/><path d="M8 3v4m8-4v4M4 10h16M8 14h.01M12 14h.01M16 14h.01M8 17h.01M12 17h.01"/></>,
    flower: <><path d="M12 21v-5"/><path d="M12 12c-3.2 0-5-1.7-5-4a3 3 0 0 1 5-2 3 3 0 0 1 5 2c0 2.3-1.8 4-5 4Z"/><path d="M12 12c-2.7 1.7-3.2 4.2-1.8 5.7a2.8 2.8 0 0 0 4.6-1.5 2.8 2.8 0 0 0 4.6-1.5c-.8-2-3.1-3-7.4-2.7ZM12 12c2.7 1.7 3.2 4.2 1.8 5.7a2.8 2.8 0 0 1-4.6-1.5 2.8 2.8 0 0 1-4.6-1.5c.8-2 3.1-3 7.4-2.7Z"/></>,
    sun: <><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></>,
    sparkle: <><path d="m12 3 1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3Z"/><path d="m19 15 .8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8L19 15ZM5 2l.7 2.3L8 5l-2.3.7L5 8l-.7-2.3L2 5l2.3-.7L5 2Z"/></>,
    moon: <path d="M20.5 15.4A8.5 8.5 0 0 1 8.6 3.5 8.5 8.5 0 1 0 20.5 15.4Z" />,
  }
  return <svg {...shared}>{paths[name] ?? paths.heart}</svg>
}

type ReplyViewProps = { exchange: Exchange; busy: boolean; onRetry: () => void }

function ReplyView({ exchange: { reply }, busy, onRetry }: ReplyViewProps) {
  const container = useRef<HTMLDivElement>(null)

  function handleRetry() {
    if (busy) return
    // The button is about to disappear, so keep keyboard focus on this reply.
    container.current?.focus()
    onRetry()
  }

  return (
    <div className={`reply reply-${reply.state}`} ref={container} tabIndex={-1}>
      <span className="visually-hidden">NaariSakhi: </span>
      {reply.state === 'answered' ? (
        <>
          <p className="answer">{reply.answer}</p>
          <h2>Sources</h2>
          <ul className="sources">
            {reply.citations.map(({ title, url }) => (
              <li key={url}>
                <a href={url}>{title}</a> <span>{new URL(url).hostname}</span>
              </li>
            ))}
          </ul>
        </>
      ) : (
        <p>{MESSAGES[reply.state]}</p>
      )}
      {reply.state === 'error' && (
        <button type="button" className="retry" aria-disabled={busy} onClick={handleRetry}>
          Retry
        </button>
      )}
    </div>
  )
}
