import { MessageCircleHeart } from "lucide-react";
import type { Prompt, PromptId } from "@/types/chat";
import { PromptPicker } from "./PromptPicker";

export function WelcomeScreen({
  onSelect,
  prompts,
  catalogStatus,
  catalogError,
  onRetryCatalog,
  disabled,
  feedback,
}: {
  onSelect: (id: PromptId) => void;
  prompts: Prompt[];
  catalogStatus: "loading" | "ready" | "error";
  catalogError: string | null;
  onRetryCatalog: () => void;
  disabled: boolean;
  feedback: string | null;
}) {
  return (
    <section className="welcome" id="top">
      <div className="welcome-kicker"><MessageCircleHeart size={16} /> A little support, a little clarity</div>
      <h1>How can I help you?</h1>
      <p className="welcome-subtitle">
        I'm here to help you explore women's health and wellness. Choose a question to get started.
      </p>
      {feedback && <p className="validation-message" role="alert">{feedback}</p>}
      <PromptPicker
        prompts={prompts}
        status={catalogStatus}
        error={catalogError}
        onSelect={onSelect}
        onRetry={onRetryCatalog}
        disabled={disabled}
      />
    </section>
  );
}
