import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, expect, test, vi } from 'vitest'
import { App } from './App.tsx'
import { sendPrompt, type Reply } from './api.ts'
import { PROMPTS } from './prompts.ts'

vi.mock('./api.ts', () => ({ sendPrompt: vi.fn() }))
const send = vi.mocked(sendPrompt)

const ANSWERED: Reply = {
  state: 'answered',
  answer: 'Synthetic answer.',
  citations: [{ title: 'Synthetic source', url: 'https://example.org/one' }],
}
const ERROR = 'I couldn’t load an answer. Please try again.'
const chip = (question: string) => screen.getByRole('button', { name: question })
const messages = () => screen.queryAllByText('You asked:').map((label) => label.parentElement)

beforeEach(() => {
  send.mockReset().mockResolvedValue(ANSWERED)
})

test('a new chat shows the title, subtitle and six chips, with no text box', () => {
  render(<App />)
  expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent('How can I help you?')
  expect(
    screen.getByText(
      'I’m here to help you explore women’s health and wellness. Choose a question to get started.',
    ),
  ).toBeVisible()
  expect(screen.getAllByRole('button').map((b) => b.textContent)).toEqual(
    PROMPTS.map((p) => p.question),
  )
  expect(screen.queryByRole('textbox')).toBeNull()
})

test.each(PROMPTS)('clicking "$question" sends it immediately', async ({ id, question }) => {
  render(<App />)
  await userEvent.click(chip(question))
  expect(send).toHaveBeenCalledExactlyOnceWith(id)
  expect(messages()[0]).toHaveTextContent(question)
  expect(await screen.findByRole('link', { name: 'Synthetic source' })).toHaveAttribute(
    'href',
    'https://example.org/one',
  )
})

test('loading and the reply are shown and announced, and chips stay available', async () => {
  const { promise, resolve: finish } = Promise.withResolvers<Reply>()
  send.mockReturnValue(promise)
  render(<App />)
  await userEvent.click(chip('What is PCOS?'))
  const status = screen.getByRole('status')
  expect(status).toHaveTextContent('Loading an answer…')

  // A second question is ignored until the first has finished.
  await userEvent.click(chip('How can I track my menstrual cycle?'))
  expect(send).toHaveBeenCalledTimes(1)

  finish(ANSWERED)
  expect(await within(status).findByText('Synthetic answer. 1 source linked.')).toBeInTheDocument()
  await userEvent.click(chip('How can I track my menstrual cycle?'))
  expect(messages()).toHaveLength(2)
})

test('retry resends the same prompt without repeating the user message', async () => {
  send.mockResolvedValueOnce({ state: 'error' }).mockResolvedValueOnce({ state: 'error' })
  render(<App />)
  await userEvent.click(chip('What is PCOS?'))
  expect(screen.getByRole('status')).toHaveTextContent(ERROR)

  await userEvent.click(await screen.findByRole('button', { name: 'Retry' }))
  await userEvent.click(await screen.findByRole('button', { name: 'Retry' }))
  expect(await screen.findByText('Synthetic answer.')).toBeVisible()
  expect(send.mock.calls).toEqual([['pcos_overview'], ['pcos_overview'], ['pcos_overview']])
  expect(messages()).toHaveLength(1)
  expect(screen.queryByRole('button', { name: 'Retry' })).toBeNull()
  expect(document.activeElement).toHaveClass('reply')
})

test.each([
  [
    'insufficient_evidence',
    'I don’t have enough information in my sources to answer this question.',
  ],
  ['invalid_request', 'That question isn’t available. Please choose one of the questions below.'],
] as const)('%s shows its message and no retry button', async (state, message) => {
  send.mockResolvedValue({ state })
  render(<App />)
  await userEvent.click(chip('What is PCOS?'))
  expect(screen.getByRole('status')).toHaveTextContent(message)
  expect(screen.getAllByText(message)).toHaveLength(2)
  expect(screen.queryByRole('button', { name: 'Retry' })).toBeNull()
})

test.each(['{Enter}', ' '])('Tab reaches the chips and key "%s" activates one', async (key) => {
  render(<App />)
  await userEvent.tab()
  await userEvent.tab()
  expect(chip(PROMPTS[1].question)).toHaveFocus()
  await userEvent.keyboard(key)
  expect(send).toHaveBeenCalledExactlyOnceWith(PROMPTS[1].id)
  expect(chip(PROMPTS[1].question)).toHaveFocus()
})
