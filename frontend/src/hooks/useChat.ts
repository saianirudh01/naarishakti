"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { CHAT_FEEDBACK } from "@/constants/chat";
import { requestChatResponse, requestPromptCatalog } from "@/lib/chat-service";
import type { AssistantMessage, Message, Prompt, PromptId } from "@/types/chat";

type CatalogStatus = "loading" | "ready" | "error";

export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [prompts, setPrompts] = useState<Prompt[]>([]);
  const [catalogStatus, setCatalogStatus] = useState<CatalogStatus>("loading");
  const [catalogError, setCatalogError] = useState<string | null>(null);
  const [catalogAttempt, setCatalogAttempt] = useState(0);
  const [pending, setPending] = useState(false);
  const [feedback, setFeedback] = useState<string | null>(null);
  const pendingRef = useRef(false);

  useEffect(() => {
    const controller = new AbortController();
    setCatalogStatus("loading");
    setCatalogError(null);

    requestPromptCatalog(controller.signal)
      .then((catalog) => {
        setPrompts(catalog);
        setCatalogStatus("ready");
      })
      .catch(() => {
        if (controller.signal.aborted) return;
        setPrompts([]);
        setCatalogStatus("error");
        setCatalogError(CHAT_FEEDBACK.promptCatalogFailure);
      });

    return () => controller.abort();
  }, [catalogAttempt]);

  const retryCatalog = useCallback(() => {
    setCatalogStatus("loading");
    setCatalogAttempt((attempt) => attempt + 1);
  }, []);

  const ask = async (requestedId: string, retryAssistantId?: string) => {
    const prompt = prompts.find((item) => item.id === requestedId);

    if (!prompt) {
      setFeedback(CHAT_FEEDBACK.invalidPrompt);
      return;
    }
    if (pendingRef.current || catalogStatus !== "ready") return;

    pendingRef.current = true;
    setPending(true);
    setFeedback(null);

    const assistantId = retryAssistantId ?? crypto.randomUUID();
    if (retryAssistantId) {
      setMessages((current) =>
        current.map((message) =>
          message.id === assistantId && message.role === "assistant"
            ? { ...message, status: "loading", content: undefined }
            : message,
        ),
      );
    } else {
      const userMessage: Message = {
        id: crypto.randomUUID(),
        role: "user",
        promptId: prompt.id,
        question: prompt.question,
      };
      const assistantMessage: AssistantMessage = {
        id: assistantId,
        role: "assistant",
        promptId: prompt.id,
        status: "loading",
      };
      setMessages((current) => [...current, userMessage, assistantMessage]);
    }

    try {
      const content = await requestChatResponse(prompt.id);
      setMessages((current) =>
        current.map((message) =>
          message.id === assistantId && message.role === "assistant"
            ? { ...message, content, status: "complete" }
            : message,
        ),
      );
    } catch {
      setMessages((current) =>
        current.map((message) =>
          message.id === assistantId && message.role === "assistant"
            ? { ...message, status: "error" }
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

  return {
    messages,
    prompts,
    catalogStatus,
    catalogError,
    retryCatalog,
    pending,
    feedback,
    ask,
    retry,
  };
}
