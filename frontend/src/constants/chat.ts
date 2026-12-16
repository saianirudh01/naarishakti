export const MOCK_RESPONSE_DELAY_MS = 850;

export const CHAT_FEEDBACK = {
  invalidPrompt: 'Please choose one of the available questions.',
  requestFailure: "I couldn't load an answer. Please try again.",
} as const;

export type MockScenario = 'success' | 'insufficient' | 'failure';
