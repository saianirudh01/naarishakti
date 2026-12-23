// Local replies for `npm run dev:placeholder`, which needs no backend.
import type { Reply } from './api.ts'
import type { PromptId } from './prompts.ts'

const attempts = new Map<PromptId, number>()

export async function placeholderReply(promptId: PromptId): Promise<Reply> {
  const attempt = (attempts.get(promptId) ?? 0) + 1
  attempts.set(promptId, attempt)
  await new Promise((resolve) => setTimeout(resolve, 1000))

  // Fixed questions stand in for the less common states, so each can be seen.
  if (promptId === 'cycle_wellness') return { state: 'insufficient_evidence' }
  if (promptId === 'pcos_overview') return { state: 'invalid_request' }
  if (promptId === 'first_prenatal_visit' && attempt === 1) return { state: 'error' }
  return {
    state: 'answered',
    answer:
      'Placeholder answer. This text only shows where a short, educational reply will appear and how long it may be. It contains no health information.',
    citations: [
      { title: 'Placeholder source one', url: 'https://example.org/one' },
      { title: 'Placeholder source two', url: 'https://example.org/two' },
    ],
  }
}
