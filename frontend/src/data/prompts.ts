import type { Prompt } from '@/types/chat';

export const prompts: Prompt[] = [
  {
    id: 'cycle_tracking',
    topic: 'Menstrual cycle tracking',
    question: 'How can I track my menstrual cycle?',
    icon: 'calendar',
  },
  {
    id: 'reproductive_health_visit',
    topic: 'Reproductive health',
    question: 'What questions can I ask at a reproductive health visit?',
    icon: 'heart',
  },
  {
    id: 'first_prenatal_visit',
    topic: 'Pregnancy',
    question: 'What can I ask at my first prenatal visit?',
    icon: 'flower',
  },
  {
    id: 'perimenopause_changes',
    topic: 'Menopause',
    question: 'What changes are common during perimenopause?',
    icon: 'sun',
  },
  {
    id: 'pcos_overview',
    topic: 'PCOS',
    question: 'What is PCOS?',
    icon: 'sparkles',
  },
  {
    id: 'cycle_wellness',
    topic: "Women's wellness",
    question: 'How can I track changes in my sleep or energy across my cycle?',
    icon: 'moon',
  },
];
