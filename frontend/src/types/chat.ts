export type PromptId = string;

export type PromptIcon = "calendar" | "heart" | "flower" | "sun" | "sparkles" | "moon";

export type Prompt = {
  id: PromptId;
  topic: string;
  question: string;
  icon: PromptIcon;
};

export type Citation = { title: string; url: string };

export type ChatResponse = {
  status: "answered" | "insufficient_evidence";
  paragraphs: string[];
  bullets?: string[];
  citations: Citation[];
  kind?: "insufficient";
};

export type MessageStatus = "loading" | "complete" | "error";

export type UserMessage = {
  id: string;
  role: "user";
  promptId: PromptId;
  question: string;
};

export type AssistantMessage = {
  id: string;
  role: "assistant";
  promptId: PromptId;
  status: MessageStatus;
  content?: ChatResponse;
};

export type Message = UserMessage | AssistantMessage;
