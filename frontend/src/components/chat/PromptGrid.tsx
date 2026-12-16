"use client";

import { CalendarDays, Heart, Flower2, Sun, Sparkles, Moon, ArrowUpRight, type LucideIcon } from "lucide-react";
import type { Prompt, PromptIcon, PromptId } from "@/types/chat";

const icons: Record<PromptIcon, LucideIcon> = {
  calendar: CalendarDays,
  heart: Heart,
  flower: Flower2,
  sun: Sun,
  sparkles: Sparkles,
  moon: Moon,
};

export function PromptGrid({
  prompts,
  onSelect,
  disabled = false,
}: {
  prompts: Prompt[];
  onSelect: (id: PromptId) => void;
  disabled?: boolean;
}) {
  return (
    <div className="prompt-grid">
      {prompts.map((prompt) => {
        const Icon = icons[prompt.icon];
        return (
          <button
            className="prompt-card"
            key={prompt.id}
            onClick={() => onSelect(prompt.id)}
            disabled={disabled}
            aria-label={`${prompt.topic}: ${prompt.question}`}
            type="button"
          >
            <span className="prompt-icon"><Icon size={19} strokeWidth={1.7} /></span>
            <span className="prompt-topic">{prompt.topic}</span>
            <span className="prompt-question">{prompt.question}</span>
            <ArrowUpRight className="prompt-arrow" size={17} aria-hidden="true" />
          </button>
        );
      })}
    </div>
  );
}
