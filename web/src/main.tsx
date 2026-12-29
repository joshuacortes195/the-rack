import { createRoot } from 'react-dom/client';
import '@fontsource-variable/archivo/wdth.css';
import './app.css';
import { App } from './App.tsx';
import { readBuild, writeBuild } from './catalog.ts';
import { WayIn, wantsWayIn } from './wayin.ts';

// goes dark before the first thing is drawn. if anything about it fails, the page just shows
let wayIn: WayIn | null = null;
try { if (wantsWayIn({ hash: location.hash, plain: writeBuild(readBuild('')), still: matchMedia('(prefers-reduced-motion: reduce)').matches, hidden: document.hidden, shelf: () => sessionStorage })) wayIn = new WayIn(); } catch { wayIn = null; }

createRoot(document.getElementById('root')!).render(<App wayIn={wayIn} />);
