import { MessageCircleHeart } from 'lucide-react';
import { prompts } from '@/data/prompts';
import type { PromptId } from '@/types/chat';
import { PromptGrid } from './PromptGrid';

export function WelcomeScreen({
  onSelect,
  disabled,
  feedback,
}: {
  onSelect: (id: PromptId) => void;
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
      <div className="section-label">
        <span>EXPLORE A TOPIC</span>
        <span>{String(prompts.length).padStart(2, '0')} QUESTIONS</span>
      </div>
      <PromptGrid onSelect={onSelect} disabled={disabled} />
    </section>
  );
}
