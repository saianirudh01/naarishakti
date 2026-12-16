import type { PromptIcon } from "@/types/chat";

// Icons are presentation metadata; prompt text and topics come from GET /api/prompts.
const promptIcons: Record<string, PromptIcon> = {
  cycle_tracking: "calendar",
  reproductive_health_visit: "heart",
  first_prenatal_visit: "flower",
  perimenopause_changes: "sun",
  pcos_overview: "sparkles",
  cycle_wellness: "moon",
};

export function getPromptIcon(promptId: string): PromptIcon {
  return promptIcons[promptId] ?? "sparkles";
}
