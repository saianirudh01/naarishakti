export const PROMPTS = [
  { id: 'cycle_tracking', question: 'How can I track my menstrual cycle?' },
  {
    id: 'reproductive_health_visit',
    question: 'What questions can I ask at a reproductive health visit?',
  },
  { id: 'first_prenatal_visit', question: 'What can I ask at my first prenatal visit?' },
  { id: 'perimenopause_changes', question: 'What changes are common during perimenopause?' },
  { id: 'pcos_overview', question: 'What is PCOS?' },
  {
    id: 'cycle_wellness',
    question: 'How can I track changes in my sleep or energy across my cycle?',
  },
] as const

export type Prompt = (typeof PROMPTS)[number]
export type PromptId = Prompt['id']
