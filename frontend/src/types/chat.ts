export type PromptId =
  | 'cycle_tracking'
  | 'reproductive_health_visit'
  | 'first_prenatal_visit'
  | 'perimenopause_changes'
  | 'pcos_overview'
  | 'cycle_wellness';

export type PromptIcon = 'calendar' | 'heart' | 'flower' | 'sun' | 'sparkles' | 'moon';

export type Prompt = {
  id: PromptId;
  topic: string;
  question: string;
  icon: PromptIcon;
};

export type Citation = { title: string; url: string };

export type MockResponse = {
  paragraphs: string[];
  bullets?: string[];
  citations: Citation[];
  kind?: 'insufficient';
};

export type MessageStatus = 'loading' | 'complete' | 'error';

export type UserMessage = {
  id: string;
  role: 'user';
  promptId: PromptId;
};

export type AssistantMessage = {
  id: string;
  role: 'assistant';
  promptId: PromptId;
  status: MessageStatus;
  content?: MockResponse;
};

export type Message = UserMessage | AssistantMessage;


