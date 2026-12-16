import { MOCK_RESPONSE_DELAY_MS, type MockScenario } from '@/constants/chat';
import { insufficientResponse, mockResponses } from '@/data/mockResponses';
import type { MockResponse, PromptId } from '@/types/chat';

export async function requestMockResponse(
  promptId: PromptId,
  scenario: MockScenario = 'success',
): Promise<MockResponse> {
  await new Promise((resolve) => setTimeout(resolve, MOCK_RESPONSE_DELAY_MS));

  if (scenario === 'failure') {
    throw new Error('Simulated mock request failure.');
  }

  if (scenario === 'insufficient') {
    return insufficientResponse;
  }

  return mockResponses[promptId] ?? insufficientResponse;
}
