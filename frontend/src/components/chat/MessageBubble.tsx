import { LoaderCircle, Sparkles, RotateCcw } from 'lucide-react';
import { CHAT_FEEDBACK } from '@/constants/chat';
import { prompts } from '@/data/prompts';
import type { Message, PromptId } from '@/types/chat';
import { CitationList } from './CitationList';

export function MessageBubble({
  message,
  onRetry,
}: {
  message: Message;
  onRetry: (assistantId: string, promptId?: PromptId) => void;
}) {
  if (message.role === 'user') {
    const prompt = prompts.find((item) => item.id === message.promptId);
    return (
      <div className="message-row user-row">
        <div className="user-bubble">{prompt?.question}</div>
      </div>
    );
  }

  if (message.status === 'loading') {
    return (
      <div className="message-row assistant-row" aria-busy="true">
        <div className="assistant-avatar"><Sparkles size={17} /></div>
        <div className="assistant-content">
          <div className="loading-text" role="status" aria-live="polite">
            <LoaderCircle size={16} className="spin" aria-hidden="true" />
            Preparing your answer...
          </div>
          <div className="typing-dots" aria-hidden="true"><i /><i /><i /></div>
        </div>
      </div>
    );
  }

  if (message.status === 'error') {
    return (
      <div className="message-row assistant-row">
        <div className="assistant-avatar"><Sparkles size={17} /></div>
        <div className="assistant-content error-state" role="alert">
          <p>{CHAT_FEEDBACK.requestFailure}</p>
          <button
            className="retry-button"
            onClick={() => onRetry(message.id, message.promptId)}
            type="button"
          >
            <RotateCcw size={14} aria-hidden="true" /> Retry
          </button>
        </div>
      </div>
    );
  }

  const content = message.content;
  return (
    <div className="message-row assistant-row">
      <div className="assistant-avatar"><Sparkles size={17} /></div>
      <div className="assistant-content" aria-live="polite">
        {content?.paragraphs.map((paragraph, index) => <p key={index}>{paragraph}</p>)}
        {content?.bullets && (
          <ul>{content.bullets.map((bullet, index) => <li key={index}>{bullet}</li>)}</ul>
        )}
        <CitationList citations={content?.citations ?? []} />
      </div>
    </div>
  );
}
