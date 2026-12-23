import { placeholderReply } from './placeholders.ts'
import type { PromptId } from './prompts.ts'

export type Citation = { title: string; url: string }

export type Reply =
  | { state: 'answered'; answer: string; citations: Citation[] }
  | { state: 'insufficient_evidence' }
  | { state: 'invalid_request' }
  | { state: 'error' }

const TIMEOUT_MS = 90_000

/** Ask one question. Always resolves: every failure becomes a state to show. */
export async function sendPrompt(promptId: PromptId): Promise<Reply> {
  if (import.meta.env.MODE === 'placeholder') return placeholderReply(promptId)
  try {
    const response = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ promptId }),
      signal: AbortSignal.timeout(TIMEOUT_MS),
    })
    if (response.status === 400) return { state: 'invalid_request' }
    if (!response.ok) return { state: 'error' }
    const data = await response.json()
    if (data.status === 'insufficient_evidence') return { state: 'insufficient_evidence' }
    if (data.status === 'answered' && data.answer && data.citations?.length) {
      return { state: 'answered', answer: data.answer, citations: data.citations }
    }
    return { state: 'error' }
  } catch {
    return { state: 'error' }
  }
}
