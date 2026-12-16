import { Heart } from 'lucide-react';

export function AppHeader() {
  return (
    <header className="header">
      <a className="brand" href="#top" aria-label="NaariSakhi home">
        <span className="brand-mark"><Heart size={18} strokeWidth={1.8} /></span>
        <span>naari<span className="brand-accent">sakhi</span></span>
      </a>
      <span className="header-note">A gentle space to learn</span>
    </header>
  );
}
