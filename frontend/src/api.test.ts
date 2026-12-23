import { afterEach, expect, test, vi } from 'vitest'
import { sendPrompt } from './api.ts'

const fetchMock = vi.fn<typeof fetch>()
vi.stubGlobal('fetch', fetchMock)
afterEach(() => fetchMock.mockReset())

const json = (body: unknown, status = 200) =>
  fetchMock.mockResolvedValue(new Response(JSON.stringify(body), { status }))

test('sends only the prompt ID', async () => {
  json({ status: 'insufficient_evidence', message: 'x' })
  await sendPrompt('pcos_overview')
  const [url, init] = fetchMock.mock.calls[0]
  expect(url).toBe('/api/chat')
  expect(init).toMatchObject({ method: 'POST', body: '{"promptId":"pcos_overview"}' })
})

test('maps every backend outcome to a chat state', async () => {
  const citations = [{ title: 'Synthetic', url: 'https://example.org' }]
  json({ status: 'answered', answer: 'Hi', citations })
  expect(await sendPrompt('pcos_overview')).toEqual({ state: 'answered', answer: 'Hi', citations })
  json({ status: 'insufficient_evidence', message: 'x' })
  expect(await sendPrompt('pcos_overview')).toEqual({ state: 'insufficient_evidence' })
  json({ error: { code: 'invalid_request' } }, 400)
  expect(await sendPrompt('pcos_overview')).toEqual({ state: 'invalid_request' })
  json({ error: { code: 'answer_unavailable' } }, 503)
  expect(await sendPrompt('pcos_overview')).toEqual({ state: 'error' })
})

test('treats network failures and unexpected bodies as retryable errors', async () => {
  fetchMock.mockRejectedValue(new TypeError('offline'))
  expect(await sendPrompt('pcos_overview')).toEqual({ state: 'error' })
  fetchMock.mockResolvedValue(new Response('<html>'))
  expect(await sendPrompt('pcos_overview')).toEqual({ state: 'error' })
  json({ status: 'answered', answer: 'No sources', citations: [] })
  expect(await sendPrompt('pcos_overview')).toEqual({ state: 'error' })
})
