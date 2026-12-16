import type { MockResponse, PromptId } from '@/types/chat';

function placeholderResponse(topic: string, bullets: string[]): MockResponse {
  return {
    paragraphs: [
      `Phase 1 educational placeholder about ${topic}. This sample is for interface demonstration only and has not been medically reviewed.`,
    ],
    bullets,
    citations: [
      {
        title: 'Placeholder educational source (not verified)',
        url: 'https://example.com/placeholder',
      },
    ],
  };
}

export const mockResponses: Record<PromptId, MockResponse> = {
  cycle_tracking: placeholderResponse('menstrual cycle tracking', [
    'Note the first day of bleeding and how long your cycle lasts.',
    'You may also record symptoms and changes over time.',
  ]),
  reproductive_health_visit: placeholderResponse('reproductive health visits', [
    'Ask about screenings that may be relevant to you.',
    'Share your health goals and any symptoms or concerns.',
  ]),
  first_prenatal_visit: placeholderResponse('a first prenatal visit', [
    'Ask what to expect during care and which tests may be offered.',
    'Bring a list of medicines, questions and health history.',
  ]),
  perimenopause_changes: placeholderResponse('perimenopause', [
    'Experiences can vary from person to person.',
    'You can note changes in periods, sleep, mood or temperature comfort.',
  ]),
  pcos_overview: placeholderResponse('PCOS', [
    'PCOS is a health topic you can discuss with a qualified clinician.',
    'A clinician can explain how symptoms and evaluation vary between people.',
  ]),
  cycle_wellness: placeholderResponse('cycle-related wellness tracking', [
    'Record sleep and energy in a consistent way each day.',
    'Look for patterns over several cycles and share notes with a clinician.',
  ]),
};

export const insufficientResponse: MockResponse = {
  kind: 'insufficient',
  paragraphs: ["I don't have enough information in my sources to answer this question."],
  citations: [],
};
