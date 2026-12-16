"use client";

import { useChat } from "@/hooks/useChat";
import { WelcomeScreen } from "./WelcomeScreen";
import { MessageList } from "./MessageList";
import { PromptPicker } from "./PromptPicker";
import type { PromptId } from "@/types/chat";

export function ChatContainer() {
  const {
    messages,
    prompts,
    catalogStatus,
    catalogError,
    retryCatalog,
    pending,
    feedback,
    ask,
    retry,
  } = useChat();
  const handleSelect = (id: PromptId) => ask(id);

  return (
    <main className="main-shell">
      {messages.length === 0 ? (
        <WelcomeScreen
          onSelect={handleSelect}
          prompts={prompts}
          catalogStatus={catalogStatus}
          catalogError={catalogError}
          onRetryCatalog={retryCatalog}
          disabled={pending}
          feedback={feedback}
        />
      ) : (
        <section className="conversation">
          <div className="conversation-heading">
            <div>
              <span className="eyebrow">YOUR CONVERSATION</span>
              <h1>Here for your questions.</h1>
            </div>
            <span className="conversation-note">Choose another topic anytime</span>
          </div>
          {feedback && <p className="validation-message" role="alert">{feedback}</p>}
          <MessageList messages={messages} onRetry={retry} />
          <div className="more-topics">
            <div className="section-label">
              <span>KEEP EXPLORING</span>
              <span>CHOOSE ANOTHER QUESTION</span>
            </div>
            <PromptPicker
              prompts={prompts}
              status={catalogStatus}
              error={catalogError}
              onSelect={handleSelect}
              onRetry={retryCatalog}
              disabled={pending}
              showSectionLabel={false}
            />
          </div>
        </section>
      )}
    </main>
  );
}
