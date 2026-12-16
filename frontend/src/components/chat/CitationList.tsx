import { ExternalLink } from 'lucide-react';
import type { Citation } from '@/types/chat';

export function CitationList({ citations }: { citations: Citation[] }) {
  if (!citations.length) return null;

  return (
    <div className="citations">
      <p className="citation-label">SOURCES <span>- Phase 1 placeholders</span></p>
      {citations.map((citation) => (
        <a
          className="citation"
          href={citation.url}
          target="_blank"
          rel="noreferrer"
          key={`${citation.url}-${citation.title}`}
          aria-label={`${citation.title} (opens in a new tab)`}
        >
          <span>{citation.title}</span>
          <ExternalLink size={14} aria-hidden="true" />
        </a>
      ))}
    </div>
  );
}
