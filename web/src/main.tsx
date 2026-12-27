import { createRoot } from 'react-dom/client';
import '@fontsource-variable/archivo/wdth.css';
import './app.css';
import { App } from './App.tsx';
import { Lights, wantsDark } from './lights.ts';

// goes dark before the first thing is drawn. if anything about it fails, the page just shows
let lights: Lights | null = null;
try { if (wantsDark({ hash: location.hash, still: matchMedia('(prefers-reduced-motion: reduce)').matches, hidden: document.hidden, shelf: () => sessionStorage })) lights = new Lights(); } catch { lights = null; }

createRoot(document.getElementById('root')!).render(<App lights={lights} />);
