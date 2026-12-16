'use client';

import { useRef, useState } from 'react';
import { CHAT_FEEDBACK, type MockScenario } from '@/constants/chat';
import { prompts } from '@/data/prompts';
import { requestMockResponse } from '@/lib/chat-service';
import type { AssistantMessage, Message, PromptId } from '@/types/chat';

export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [pending, setPending] = useState(false);
  const [feedback, setFeedback] = useState<string | null>(null);
  const pendingRef = useRef(false);

  const ask = async (
    requestedId: string,
    retryAssistantId?: string,
    scenario: MockScenario = 'success',
  ) => {
    const prompt = prompts.find((item) => item.id === requestedId);

    if (!prompt) {
      setFeedback(CHAT_FEEDBACK.invalidPrompt);
      return;
    }
    if (pendingRef.current) return;

    pendingRef.current = true;
    setPending(true);
    setFeedback(null);

    const assistantId = retryAssistantId ?? crypto.randomUUID();
    if (retryAssistantId) {
      setMessages((current) =>
        current.map((message) =>
          message.id === assistantId && message.role === 'assistant'
            ? { ...message, status: 'loading', content: undefined }
            : message,
        ),
      );
    } else {
      const userMessage: Message = {
        id: crypto.randomUUID(),
        role: 'user',
        promptId: prompt.id,
      };
      const assistantMessage: AssistantMessage = {
        id: assistantId,
        role: 'assistant',
        promptId: prompt.id,
        status: 'loading',
      };
      setMessages((current) => [...current, userMessage, assistantMessage]);
    }

    try {
      const content = await requestMockResponse(prompt.id, scenario);
      setMessages((current) =>
        current.map((message) =>
          message.id === assistantId && message.role === 'assistant'
            ? { ...message, content, status: 'complete' }
            : message,
        ),
      );
    } catch {
      setMessages((current) =>
        current.map((message) =>
          message.id === assistantId && message.role === 'assistant'
            ? { ...message, status: 'error' }
            : message,
        ),
      );
    } finally {
      pendingRef.current = false;
      setPending(false);
    }
  };

  const retry = (assistantId: string, promptId?: PromptId) =>
    promptId ? ask(promptId, assistantId) : undefined;

  return { messages, pending, feedback, ask, retry };
}
