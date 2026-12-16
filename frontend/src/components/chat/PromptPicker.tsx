"use client";

import { LoaderCircle, RotateCcw } from "lucide-react";
import { CHAT_FEEDBACK } from "@/constants/chat";
import type { Prompt, PromptId } from "@/types/chat";
import { PromptGrid } from "./PromptGrid";

export function PromptPicker({
  prompts,
  status,
  error,
  onSelect,
  onRetry,
  disabled = false,
  showSectionLabel = true,
}: {
  prompts: Prompt[];
  status: "loading" | "ready" | "error";
  error: string | null;
  onSelect: (id: PromptId) => void;
  onRetry: () => void;
  disabled?: boolean;
  showSectionLabel?: boolean;
}) {
  if (status === "loading") {
    return (
      <p className="catalog-status" role="status" aria-live="polite">
        <LoaderCircle size={15} className="spin" aria-hidden="true" /> {CHAT_FEEDBACK.promptCatalogLoading}
      </p>
    );
  }

  if (status === "error") {
    return (
      <div className="catalog-error" role="alert">
        <p>{error ?? CHAT_FEEDBACK.promptCatalogFailure}</p>
        <button className="retry-button" onClick={onRetry} type="button">
          <RotateCcw size={14} aria-hidden="true" /> Retry questions
        </button>
      </div>
    );
  }

  return (
    <>
      {showSectionLabel && (
        <div className="section-label">
          <span>EXPLORE A TOPIC</span>
          <span>{String(prompts.length).padStart(2, "0")} QUESTIONS</span>
        </div>
      )}
      <PromptGrid prompts={prompts} onSelect={onSelect} disabled={disabled} />
    </>
  );
}
