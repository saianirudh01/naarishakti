import { MessageBubble } from './MessageBubble';
import type { Message, PromptId } from '@/types/chat';

export function MessageList({
  messages,
  onRetry,
}: {
  messages: Message[];
  onRetry: (id: string, promptId?: PromptId) => void;
}) {
  return (
    <div className="messages" aria-label="Conversation" role="log" aria-live="polite">
      {messages.map((message) => (
        <MessageBubble key={message.id} message={message} onRetry={onRetry} />
      ))}
    </div>
  );
}
