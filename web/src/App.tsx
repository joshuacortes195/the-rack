import { useCallback, useEffect, useRef, useState } from 'react';
import { kindsOf, partsOf, readBuild, startBuild, writeBuild, type Build, type Item } from './catalog.ts';
import type { Lights } from './lights.ts';
import { Stage } from './stage.ts';

const SIDES = [['guns', 'Guns'], ['bows', 'Bows']] as const;

// the card sits under the picture on anything held upright, and beside it everywhere else
const UPRIGHT = matchMedia('(max-width: 900px) and (orientation: portrait)');
// a touch screen with a share menu of its own
const PHONE = 'share' in navigator && matchMedia('(pointer: coarse)').matches;

export function App({ lights }: { lights: Lights | null }) {
  const [build, setBuild] = useState<Build>(() => readBuild(location.hash));
  const [state, setState] = useState<'loading' | 'ready' | 'failed'>('loading');
  const [view, setView] = useState('whole');
  const [said, setSaid] = useState('');
  // which half of the rack is open to pick from, or none while building
  const [picking, setPicking] = useState<Item['side'] | null>(null);
  const canvas = useRef<HTMLCanvasElement>(null), stage = useRef<Stage | null>(null), panel = useRef<HTMLElement>(null), nav = useRef<HTMLElement>(null), looks = useRef<HTMLDivElement>(null), scroll = useRef<HTMLDivElement>(null);
  const { item, size, finish, extra, specs } = partsOf(build);

  // starts the 3d room once, and tells it how much the panel covers
  useEffect(() => {
    const s = stage.current = new Stage(canvas.current!);
    if (import.meta.env.DEV) Object.assign(window, { stage: s });
    lights?.use(s);
    const measure = () => {
      const box = panel.current!.getBoundingClientRect(), side = !UPRIGHT.matches, under = 1 - looks.current!.getBoundingClientRect().top / innerHeight;
      // a short screen has no room behind the buttons, so tall bows stay between them
      const short = side && innerHeight <= 520;
      s.setCovered(side ? 1 - box.left / innerWidth : 0, side && !short ? 0 : under, short ? nav.current!.getBoundingClientRect().bottom / innerHeight : 0);
    };
    measure();
    const watch = new ResizeObserver(measure);
    watch.observe(panel.current!);
    addEventListener('resize', measure);
    // a pasted link changes the build without a reload
    const hash = () => { setBuild(readBuild(location.hash)); setView('whole'); };
    addEventListener('hashchange', hash);
    return () => { watch.disconnect(); removeEventListener('resize', measure); removeEventListener('hashchange', hash); s.dispose(); stage.current = null; };
  }, [lights]);

  const put = useCallback(async (b: Build) => {
    const slow = setTimeout(() => setState('loading'), 150);
    const ok = await stage.current?.show(b);
    clearTimeout(slow);
    setState(ok ? 'ready' : 'failed');
    lights?.ready();
  }, [lights]);
  // the link in the address bar always matches what's on the stand
  useEffect(() => { void put(build); history.replaceState(null, '', writeBuild(build)); }, [build, put]);
  // a new item opens on its first view
  useEffect(() => { stage.current?.look(item.views[0], true); }, [item]);

  const go = (id: string) => { const v = item.views.find((x) => x.id === id); if (v) { stage.current?.look(v); setView(id); } };
  const change = (next: Partial<Build>) => { setBuild({ ...build, ...next }); setSaid(''); };
  // every item starts on the whole thing
  const open = (i: Item) => { if (i.id !== item.id) { change(startBuild(i)); setView('whole'); } browse(null); };
  // swaps the card between the list and the build, starting at its top
  const browse = (side: Item['side'] | null) => { setPicking(side); scroll.current?.scrollTo(0, 0); };
  const share = async () => {
    // phones have their own share menu. closing it is not a problem to report
    if (PHONE) { await navigator.share({ title: `${item.brand} ${item.name}`, url: location.href }).catch(() => {}); return; }
    try { await navigator.clipboard.writeText(location.href); setSaid('Link copied'); } catch { setSaid('Copy the address from your browser'); }
  };

  return (
    <main>
      <div className="backdrop" />
      <canvas ref={canvas} className="stage" tabIndex={0} role="img" aria-label={`${item.brand} ${item.name} in 3D. Arrow keys turn it, plus and minus zoom`} />
      <header>
        <h1>The Rack</h1>
        <nav ref={nav} aria-label="What's on the rack">
          {SIDES.map(([side, name]) => (
            <button key={side} type="button" aria-pressed={(picking ?? item.side) === side} onClick={() => browse(side)}>{name}</button>
          ))}
        </nav>
      </header>
      <div className="views" ref={looks} role="group" aria-label="Where to look">
        {item.views.map((v) => <button key={v.id} type="button" aria-pressed={view === v.id} onClick={() => go(v.id)}>{v.name}</button>)}
      </div>
      {state !== 'ready' && (
        <div className="wait" role="status">
          {state === 'loading' ? 'Setting it up' : <>That didn't load. <button type="button" onClick={() => void put(build)}>Try again</button></>}
        </div>
      )}
      <section className="panel" ref={panel} aria-label="Your build">
        <div className="scroll" ref={scroll}>
          {picking ? kindsOf(picking).map(([kind, items]) => (
            <section key={kind} className="shelf">
              <h2>{kind}</h2>
              {items.map((i) => (
                <button key={i.id} type="button" aria-current={i.id === item.id || undefined} onClick={() => open(i)}>
                  <img src={`./pictures/${i.id}.webp`} alt="" width={i.views[0].tall ? 64 : 150} height={i.views[0].tall ? 96 : i.side === 'bows' ? 74 : 50} loading="lazy" />
                  <span>{i.brand}<b>{i.name}</b></span>
                </button>
              ))}
            </section>
          )) : <>
          <button type="button" className="back" onClick={() => browse(item.side)}>All {item.side}</button>
          <p className="kind">{item.kind}</p>
          <h2>{item.brand} {item.name}</h2>
          <p className="about">{item.about}</p>
          {item.sizes.length > 1 && (
            <Choice name={item.sizeName}>
              {item.sizes.map((s) => <button key={s.id} type="button" aria-pressed={s.id === size.id} onClick={() => change({ size: s.id })}>{s.name}</button>)}
            </Choice>
          )}
          {size.id !== item.shows && <p className="note">The model is the {item.sizes.find((s) => s.id === item.shows)!.name}{item.side === 'bows' ? ' inch' : ''} one. The numbers below are for your pick.</p>}
          {item.finishes.length > 1 && (
            <Choice name={item.finishName} value={finish.name}>
              {item.finishes.map((f) => (
                <button key={f.id} type="button" className="swatch" aria-label={f.name} aria-pressed={f.id === finish.id} onClick={() => change({ finish: f.id })}><i style={{ background: f.swatch }} /></button>
              ))}
            </Choice>
          )}
          {item.extras.length > 0 && (
            <Choice name={item.extraName}>
              <button type="button" aria-pressed={!extra} onClick={() => change({ extra: '' })}>None</button>
              {item.extras.map((e) => <button key={e.id} type="button" aria-pressed={extra?.id === e.id} onClick={() => change({ extra: e.id })}>{e.name}</button>)}
            </Choice>
          )}
          <dl>{specs.map(([name, value]) => <div key={name}><dt>{name}</dt><dd>{value}</dd></div>)}</dl>
          <p className="note">
            Numbers are from <a href={item.from} target="_blank" rel="noreferrer">{item.page ?? item.brand}</a>{extra && <> and <a href={extra.from} target="_blank" rel="noreferrer">{extra.name.split(' ')[0]}</a></>}. I modeled everything from pictures, so small details differ. Names belong to their owners, and none of them are part of this site.
          </p>
          </>}
        </div>
        {!picking && <div className="foot"><span role="status">{said}</span><button type="button" className="main" onClick={() => void share()}>{PHONE ? 'Share this build' : 'Copy link to this build'}</button></div>}
      </section>
    </main>
  );
}

// one row of buttons to pick from
function Choice({ name, value, children }: { name: string; value?: string; children: React.ReactNode }) {
  return <fieldset><legend>{name}{value && <b>{value}</b>}</legend><div>{children}</div></fieldset>;
}
