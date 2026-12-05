import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Easing,
  Freeze,
  OffthreadVideo,
  Sequence,
  interpolate,
  random,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import captionsRaw from './captions.json';

// ---------------------------------------------------------------- timing
export const FPS = 30;
const INTRO_S = 4;
const INTERVIEW_S = 99.45; // length of trimmed footage
const OUTRO_S = 6;
const OUTRO_START_S = INTRO_S + INTERVIEW_S - 0.5; // outro overlaps the last 0.5 s
export const TOTAL_FRAMES = Math.round((OUTRO_START_S + OUTRO_S) * FPS);

// ---------------------------------------------------------------- theme
const C = {
  navy: '#0A1A3A',
  navy2: '#12306B',
  cyan: '#2BC4F0',
  gold: '#F6B93B',
  white: '#FFFFFF',
};
const FONT = 'Inter, "Inter Display", sans-serif';

type Word = {t: string; s: number; e: number};
type Cap = {t: string; s: number; e: number; sp: string; words: Word[]};
const captions = captionsRaw as Cap[];

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.bezier(0.22, 1, 0.36, 1);

// show/hide factor for an element living between inT and outT (seconds)
const useInOut = (t: number, inT: number, outT: number, dur = 0.45) => {
  const a = interpolate(t, [inT, inT + dur], [0, 1], {...clamp, easing: ease});
  const b = interpolate(t, [outT - dur * 0.8, outT], [1, 0], {...clamp, easing: Easing.in(Easing.cubic)});
  return Math.min(a, b);
};

// ---------------------------------------------------------------- camera
type Framing = {cx: number; cy: number; s: number};
const F: Record<string, Framing> = {
  wide: {cx: 960, cy: 540, s: 1},
  host: {cx: 640, cy: 560, s: 1.42},
  guest: {cx: 1280, cy: 560, s: 1.42},
};
const SHOTS: {t: number; f: keyof typeof F}[] = [
  {t: 0, f: 'guest'},
  {t: 13.4, f: 'host'},
  {t: 23.5, f: 'guest'},
  {t: 41.0, f: 'host'},
  {t: 44.95, f: 'guest'},
  {t: 63.8, f: 'host'},
  {t: 69.3, f: 'guest'},
  {t: 89.9, f: 'host'},
  {t: 98.5, f: 'wide'},
];

const Camera: React.FC<{t: number}> = ({t}) => {
  let i = 0;
  for (let k = 0; k < SHOTS.length; k++) if (t >= SHOTS[k].t) i = k;
  const shot = SHOTS[i];
  const end = SHOTS[i + 1]?.t ?? INTERVIEW_S;
  const fr = F[shot.f];
  const push = interpolate(t, [shot.t, end], [0, 0.045], clamp);
  const s = fr.s * (1 + push);
  const hw = 960 / s;
  const hh = 540 / s;
  const cx = Math.min(Math.max(fr.cx, hw), 1920 - hw);
  const cy = Math.min(Math.max(fr.cy, hh), 1080 - hh);
  return (
    <AbsoluteFill style={{overflow: 'hidden', backgroundColor: 'black'}}>
      <div
        style={{
          position: 'absolute',
          width: 1920,
          height: 1080,
          transformOrigin: '0 0',
          transform: `translate(${960 - cx * s}px, ${540 - cy * s}px) scale(${s})`,
        }}
      >
        {t < 1.05 ? (
          // the first second of the source still has the old TV wipe in it: hold a clean frame instead
          <Freeze frame={32}>
            <OffthreadVideo src={staticFile('interview.mp4')} muted style={{width: 1920, height: 1080}} />
          </Freeze>
        ) : (
          <OffthreadVideo src={staticFile('interview.mp4')} muted style={{width: 1920, height: 1080}} />
        )}
      </div>
      {/* soft vignette */}
      <AbsoluteFill
        style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.35) 100%)'}}
      />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- icons
const Icon: React.FC<{name: string; size?: number; color?: string}> = ({name, size = 40, color = C.white}) => {
  const p = {fill: 'none', stroke: color, strokeWidth: 2.2, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const};
  const paths: Record<string, React.ReactNode> = {
    trophy: (
      <>
        <path {...p} d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0V4z" />
        <path {...p} d="M7 6H4v1a3 3 0 0 0 3 3M17 6h3v1a3 3 0 0 1-3 3" />
      </>
    ),
    star: <path {...p} d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z" />,
    calendar: (
      <>
        <rect {...p} x="3" y="5" width="18" height="16" rx="2" />
        <path {...p} d="M3 10h18M8 3v4M16 3v4" />
      </>
    ),
    pin: (
      <>
        <path {...p} d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z" />
        <circle {...p} cx="12" cy="9.5" r="2.5" />
      </>
    ),
    people: (
      <>
        <circle {...p} cx="9" cy="8" r="3.2" />
        <path {...p} d="M3 20a6 6 0 0 1 12 0M16 4.5a3.2 3.2 0 0 1 0 6.4M18 14.5a6 6 0 0 1 3 5.5" />
      </>
    ),
    mic: (
      <>
        <rect {...p} x="9" y="3" width="6" height="11" rx="3" />
        <path {...p} d="M5 11a7 7 0 0 0 14 0M12 18v3" />
      </>
    ),
    chat: <path {...p} d="M4 5h16v11H9l-5 4z" />,
    flag: <path {...p} d="M5 21V4M5 4h11l-2 4 2 4H5" />,
    book: <path {...p} d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2zM4 19V5" />,
    bolt: <path {...p} d="M13 3L5 14h6l-1 7 8-11h-6z" />,
    check: <path {...p} d="M5 12.5l4.5 4.5L19 7.5" />,
    rocket: (
      <>
        <path {...p} d="M12 3c4 2 6 6 5 11l-3 3h-4l-3-3c-1-5 1-9 5-11z" />
        <circle {...p} cx="12" cy="10" r="1.8" />
        <path {...p} d="M9 17l-2 4M15 17l2 4" />
      </>
    ),
    heart: <path {...p} d="M12 20s-7-4.5-7-10a4 4 0 0 1 7-2.5A4 4 0 0 1 19 10c0 5.5-7 10-7 10z" />,
  };
  return (
    <svg width={size} height={size} viewBox="0 0 24 24">
      {paths[name]}
    </svg>
  );
};

// ---------------------------------------------------------------- side panel with items
type Item = {at: number; icon: string; text: string; sub?: string; big?: string; accent?: string};

const PanelItem: React.FC<{t: number; it: Item; side: 'left' | 'right'}> = ({t, it, side}) => {
  const {fps} = useVideoConfig();
  const f = Math.round((t - it.at) * fps);
  const sp = spring({frame: f, fps, config: {damping: 16, mass: 0.7}});
  if (t < it.at) return null;
  const dir = side === 'left' ? -1 : 1;
  const acc = it.accent ?? C.cyan;
  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: 22,
        padding: '20px 26px',
        marginBottom: 16,
        borderRadius: 18,
        background: 'linear-gradient(135deg, rgba(10,26,58,0.92), rgba(18,48,107,0.86))',
        borderLeft: `6px solid ${acc}`,
        boxShadow: '0 12px 40px rgba(0,0,0,0.35)',
        transform: `translateX(${(1 - sp) * 80 * dir}px) scale(${0.9 + 0.1 * sp})`,
        opacity: sp,
      }}
    >
      {it.big ? (
        <div style={{fontSize: 68, fontWeight: 800, color: acc, minWidth: 92, textAlign: 'center', lineHeight: 1}}>
          {it.big}
        </div>
      ) : (
        <div
          style={{
            width: 70,
            height: 70,
            minWidth: 70,
            borderRadius: 35,
            background: `${acc}22`,
            border: `2px solid ${acc}`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <Icon name={it.icon} size={38} color={acc} />
        </div>
      )}
      <div>
        <div style={{fontSize: 34, fontWeight: 700, color: C.white, lineHeight: 1.15}}>{it.text}</div>
        {it.sub && <div style={{fontSize: 25, fontWeight: 500, color: '#BFD7F5', marginTop: 6}}>{it.sub}</div>}
      </div>
    </div>
  );
};

const Panel: React.FC<{t: number; inT: number; outT: number; side: 'left' | 'right'; title: string; items: Item[]}> = ({
  t,
  inT,
  outT,
  side,
  title,
  items,
}) => {
  const v = useInOut(t, inT, outT);
  if (v <= 0) return null;
  return (
    <div
      style={{
        position: 'absolute',
        top: 100,
        [side]: 80,
        width: 640,
        opacity: v,
        transform: `translateX(${(1 - v) * (side === 'left' ? -60 : 60)}px)`,
      }}
    >
      <div style={{display: 'flex', alignItems: 'center', gap: 14, marginBottom: 20}}>
        <div style={{width: 46, height: 6, borderRadius: 3, background: C.gold}} />
        <div
          style={{
            fontSize: 26,
            fontWeight: 800,
            letterSpacing: 4,
            color: C.white,
            textTransform: 'uppercase',
            textShadow: '0 2px 12px rgba(0,0,0,0.7)',
          }}
        >
          {title}
        </div>
      </div>
      {items.map((it, i) => (
        <PanelItem key={i} t={t} it={it} side={side} />
      ))}
    </div>
  );
};

// ---------------------------------------------------------------- lower third
const LowerThird: React.FC<{t: number; inT: number; outT: number; name: string; role: string; side?: 'left' | 'right'}> = ({
  t,
  inT,
  outT,
  name,
  role,
  side = 'left',
}) => {
  const v = useInOut(t, inT, outT, 0.6);
  if (v <= 0) return null;
  const bar = interpolate(t, [inT, inT + 0.5], [0, 1], {...clamp, easing: ease});
  const txt = interpolate(t, [inT + 0.2, inT + 0.8], [0, 1], {...clamp, easing: ease});
  return (
    <div style={{position: 'absolute', bottom: 200, [side]: 80, opacity: v, display: 'flex'}}>
      <div style={{width: 10, background: C.gold, borderRadius: 5, transform: `scaleY(${bar})`}} />
      <div
        style={{
          overflow: 'hidden',
          clipPath: `inset(0 ${(1 - bar) * 100}% 0 0)`,
          background: 'linear-gradient(90deg, rgba(10,26,58,0.95), rgba(18,48,107,0.88))',
          padding: '18px 36px 20px 28px',
          borderRadius: '0 14px 14px 0',
        }}
      >
        <div style={{fontSize: 50, fontWeight: 800, color: C.white, transform: `translateY(${(1 - txt) * 30}px)`, opacity: txt}}>
          {name}
        </div>
        <div
          style={{
            fontSize: 28,
            fontWeight: 500,
            color: C.cyan,
            marginTop: 4,
            transform: `translateY(${(1 - txt) * 20}px)`,
            opacity: txt,
          }}
        >
          {role}
        </div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- question card
const Question: React.FC<{t: number; inT: number; outT: number; num: number; text: string}> = ({t, inT, outT, num, text}) => {
  const {fps} = useVideoConfig();
  const v = useInOut(t, inT, outT);
  if (v <= 0) return null;
  const sp = spring({frame: Math.round((t - inT) * fps), fps, config: {damping: 13}});
  return (
    <div
      style={{
        position: 'absolute',
        top: 110,
        right: 80,
        width: 640,
        opacity: v,
        transform: `translateY(${(1 - sp) * -40}px)`,
      }}
    >
      <div style={{display: 'flex', alignItems: 'center', gap: 18}}>
        <div
          style={{
            width: 86,
            height: 86,
            borderRadius: 43,
            background: C.gold,
            color: C.navy,
            fontSize: 50,
            fontWeight: 800,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            transform: `scale(${sp})`,
          }}
        >
          {num}
        </div>
        <div style={{fontSize: 30, fontWeight: 800, letterSpacing: 6, color: C.white, textShadow: '0 2px 12px rgba(0,0,0,0.7)'}}>
          ВОПРОС
        </div>
      </div>
      <div
        style={{
          marginTop: 18,
          padding: '24px 30px',
          borderRadius: 18,
          background: 'linear-gradient(135deg, rgba(10,26,58,0.93), rgba(18,48,107,0.88))',
          borderTop: `5px solid ${C.cyan}`,
          fontSize: 42,
          fontWeight: 700,
          color: C.white,
          lineHeight: 1.2,
          boxShadow: '0 12px 40px rgba(0,0,0,0.35)',
          clipPath: `inset(0 ${(1 - sp) * 100}% 0 0 round 18px)`,
        }}
      >
        {text}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- closing card + confetti
const Confetti: React.FC<{t: number; t0: number}> = ({t, t0}) => {
  const dt = t - t0;
  if (dt < 0 || dt > 6) return null;
  const cols = [C.gold, C.cyan, '#FFFFFF', '#FF6B8B', '#7CF29A'];
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {new Array(90).fill(0).map((_, i) => {
        const x0 = 1000 + 920 * random(`x${i}`);
        const vy = 220 + 260 * random(`v${i}`);
        const delay = random(`d${i}`) * 1.2;
        const tt = dt - delay;
        if (tt < 0) return null;
        const y = -40 + vy * tt;
        const x = x0 + Math.sin(tt * 3 + i) * 40;
        const r = tt * 360 * (random(`r${i}`) - 0.5) * 2;
        const op = interpolate(dt, [4.5, 6], [1, 0], clamp);
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: x,
              top: y,
              width: 14,
              height: 22,
              background: cols[i % cols.length],
              borderRadius: 3,
              transform: `rotate(${r}deg)`,
              opacity: op,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- subtitles
const Subtitles: React.FC<{t: number}> = ({t}) => {
  const {fps} = useVideoConfig();
  const idx = captions.findIndex((c, i) => {
    const next = captions[i + 1];
    const end = Math.min(c.e + 0.4, next ? next.s - 0.02 : c.e + 0.4);
    return t >= c.s - 0.08 && t <= end;
  });
  if (idx < 0) return null;
  const c = captions[idx];
  const sp = spring({frame: Math.round((t - c.s + 0.08) * fps), fps, config: {damping: 18, mass: 0.6}});
  return (
    <div style={{position: 'absolute', bottom: 64, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
      <div
        style={{
          maxWidth: 1500,
          padding: '14px 32px 16px',
          borderRadius: 16,
          background: 'rgba(6,14,32,0.72)',
          fontSize: 48,
          fontWeight: 600,
          lineHeight: 1.25,
          textAlign: 'center',
          color: C.white,
          transform: `translateY(${(1 - sp) * 18}px)`,
          opacity: Math.min(1, sp * 1.4),
        }}
      >
        {c.words.map((w, i) => {
          const active = t >= w.s - 0.03 && t < (c.words[i + 1]?.s ?? w.e + 0.3);
          const past = t >= w.s;
          return (
            <span
              key={i}
              style={{
                color: active ? C.gold : past ? C.white : 'rgba(255,255,255,0.72)',
                marginRight: 12,
                display: 'inline-block',
              }}
            >
              {w.t}
            </span>
          );
        })}
      </div>
    </div>
  );
};
// ---------------------------------------------------------------- intro
const Intro: React.FC<{tg: number}> = ({tg}) => {
  const {fps} = useVideoConfig();
  const f = Math.round(tg * fps);
  const s1 = spring({frame: f - 8, fps, config: {damping: 14}});
  const s2 = spring({frame: f - 22, fps, config: {damping: 15}});
  const s3 = spring({frame: f - 34, fps, config: {damping: 16}});
  const line = interpolate(tg, [0.5, 1.4], [0, 1], {...clamp, easing: ease});
  // exit wipe: navy panel slides off to the right, revealing footage
  const wipe = interpolate(tg, [INTRO_S - 0.15, INTRO_S + 1.15], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  if (wipe >= 1) return null;
  const x = wipe * 2100;
  return (
    <AbsoluteFill style={{clipPath: `inset(0 0 0 ${x}px)`}}>
      <AbsoluteFill style={{background: `radial-gradient(circle at 30% 40%, ${C.navy2}, ${C.navy} 70%)`}} />
      <AbsoluteFill style={{opacity: 0.35}}>
        <OffthreadVideo
          src={staticFile('interview.mp4')}
          muted
          startFrom={30 * 30}
          style={{width: 1920, height: 1080, filter: 'blur(22px) brightness(0.6)', transform: 'scale(1.15)'}}
        />
      </AbsoluteFill>
      {/* rotating rings */}
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        {[220, 320, 430].map((r, i) => (
          <circle
            key={r}
            cx={1460}
            cy={540}
            r={r}
            fill="none"
            stroke={i === 1 ? C.gold : C.cyan}
            strokeOpacity={0.55 - i * 0.12}
            strokeWidth={i === 1 ? 4 : 2.5}
            strokeDasharray={`${r * 1.2} ${r * 0.5}`}
            transform={`rotate(${tg * (i % 2 ? -40 : 30) + i * 60} 1460 540)`}
            style={{opacity: interpolate(tg, [0.1 + i * 0.15, 0.8 + i * 0.15], [0, 1], clamp)}}
          />
        ))}
        <circle cx={1460} cy={540} r={120 * s1} fill={C.cyan} fillOpacity={0.15} />
      </svg>
      <div style={{position: 'absolute', left: 1460 - 70, top: 540 - 70, transform: `scale(${s1})`}}>
        <Icon name="mic" size={140} color={C.white} />
      </div>
      {/* text block */}
      <div style={{position: 'absolute', left: 150, top: 330}}>
        <div
          style={{
            fontSize: 30,
            fontWeight: 700,
            letterSpacing: 10,
            color: C.cyan,
            opacity: s2,
            transform: `translateX(${(1 - s2) * -40}px)`,
          }}
        >
          УЧЕНИЧЕСКИЙ КЕНГАШ
        </div>
        <div
          style={{
            fontSize: 150,
            fontWeight: 900,
            color: C.white,
            lineHeight: 1,
            marginTop: 10,
            letterSpacing: 4,
            opacity: s1,
            transform: `translateY(${(1 - s1) * 60}px)`,
          }}
        >
          ИНТЕРВЬЮ
        </div>
        <div style={{height: 8, width: 560 * line, background: C.gold, borderRadius: 4, margin: '26px 0'}} />
        <div style={{fontSize: 56, fontWeight: 700, color: C.white, opacity: s3, transform: `translateY(${(1 - s3) * 30}px)`}}>
          Рустамов Шохруз
        </div>
        <div
          style={{
            fontSize: 32,
            fontWeight: 500,
            color: '#BFD7F5',
            marginTop: 8,
            opacity: s3,
            transform: `translateY(${(1 - s3) * 30}px)`,
          }}
        >
          Призёр республиканского этапа «Келажак маркази»
        </div>
      </div>
      {/* leading edge of the wipe */}
      {wipe > 0 && <div style={{position: 'absolute', left: x - 4, top: 0, bottom: 0, width: 26, background: C.gold}} />}
      {wipe > 0 && <div style={{position: 'absolute', left: x + 22, top: 0, bottom: 0, width: 12, background: C.cyan}} />}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- outro
const Outro: React.FC<{tg: number}> = ({tg}) => {
  const {fps} = useVideoConfig();
  const lt = tg - OUTRO_START_S;
  if (lt < 0) return null;
  const v = interpolate(lt, [0, 0.8], [0, 1], {...clamp, easing: ease});
  const s1 = spring({frame: Math.round((lt - 0.4) * fps), fps, config: {damping: 14}});
  const s2 = spring({frame: Math.round((lt - 0.8) * fps), fps, config: {damping: 15}});
  const fadeOut = interpolate(lt, [OUTRO_S - 0.8, OUTRO_S], [1, 0], clamp);
  return (
    <AbsoluteFill style={{opacity: v * fadeOut}}>
      <AbsoluteFill style={{background: `radial-gradient(circle at 50% 40%, ${C.navy2}EE, ${C.navy}F5 70%)`}} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column'}}>
        <div style={{transform: `scale(${s1})`, marginBottom: 30}}>
          <Icon name="heart" size={110} color={C.gold} />
        </div>
        <div style={{fontSize: 110, fontWeight: 900, color: C.white, opacity: s1, transform: `translateY(${(1 - s1) * 40}px)`}}>
          Спасибо за просмотр!
        </div>
        <div style={{height: 7, width: 420 * s2, background: C.cyan, borderRadius: 4, margin: '30px 0'}} />
        <div style={{fontSize: 40, fontWeight: 600, color: '#BFD7F5', opacity: s2}}>Гость: Рустамов Шохруз · 11 «В», школа №1</div>
        <div style={{fontSize: 34, fontWeight: 500, color: C.cyan, opacity: s2, marginTop: 12}}>
          Ученический Кенгаш · «Келажак маркази»
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- graphics plan (interview time, seconds)
const POPS: number[] = [];
const items = (list: Item[]) => {
  list.forEach((i) => POPS.push(i.at));
  return list;
};

const PANELS = [
  {
    inT: 4.9,
    outT: 13.3,
    side: 'left' as const,
    title: 'Достижения',
    items: items([
      {at: 5.1, icon: 'people', text: 'Лидер ученического Кенгаша', sub: 'областной уровень'},
      {at: 9.8, icon: 'trophy', text: '2 место', sub: 'республиканский этап «Келажак маркази»', accent: C.gold},
    ]),
  },
  {
    inT: 23.7,
    outT: 40.9,
    side: 'left' as const,
    title: 'Как всё началось',
    items: items([
      {at: 23.9, icon: 'calendar', big: '≈6', text: 'месяцев назад', sub: 'начало пути'},
      {at: 26.3, icon: 'star', text: 'Конкурсы и мероприятия', sub: 'активное участие'},
      {at: 29.9, icon: 'mic', text: 'Дебаты', sub: 'стал ментором · спикер и дебатер'},
      {at: 36.2, icon: 'people', text: 'Новые друзья', sub: '→ узнал о «Келажак маркази»', accent: C.gold},
    ]),
  },
  {
    inT: 45.1,
    outT: 63.6,
    side: 'left' as const,
    title: 'Секрет лидерства',
    items: items([
      {at: 47.4, icon: 'flag', text: 'Лидер с детства', sub: 'не первое соревнование'},
      {at: 53.2, icon: 'trophy', big: '1', text: 'первые места', sub: 'в детских соревнованиях'},
      {at: 58.0, icon: 'bolt', text: 'Опыт помог', sub: 'в новом конкурсе'},
      {at: 61.6, icon: 'star', big: '2', text: 'место', sub: 'республиканский этап', accent: C.gold},
    ]),
  },
  {
    inT: 69.4,
    outT: 89.6,
    side: 'left' as const,
    title: 'Республиканский этап',
    items: items([
      {at: 69.6, icon: 'calendar', big: '4', text: 'дня', sub: 'длился конкурс'},
      {at: 77.7, icon: 'pin', text: 'Ташкент', sub: '«Келажак маркази»'},
      {at: 80.6, icon: 'people', text: 'Встреча с министрами', sub: 'IT и образования'},
      {at: 85.0, icon: 'check', text: 'Сложные задания', sub: 'все справились', accent: C.gold},
    ]),
  },
  {
    inT: 91.5,
    outT: 98.6,
    side: 'right' as const,
    title: 'Мы гордимся!',
    items: items([
      {at: 91.7, icon: 'trophy', text: 'Новых побед', accent: C.gold},
      {at: 94.6, icon: 'rocket', text: 'Интересных проектов'},
      {at: 96.8, icon: 'star', text: 'Больших успехов', sub: 'в будущем и в жизни'},
    ]),
  },
];

const QUESTIONS = [
  {inT: 18.3, outT: 23.4, num: 1, text: 'Как начался твой путь в ученическом Кенгаше?'},
  {inT: 41.2, outT: 44.9, num: 2, text: 'Что помогло стать лидером на областном уровне?'},
  {inT: 64.0, outT: 69.2, num: 3, text: 'Как проходил республиканский этап конкурса?'},
];
QUESTIONS.forEach((q) => POPS.push(q.inT));

// ---------------------------------------------------------------- main
export const Interview: React.FC = () => {
  const frame = useCurrentFrame();
  const tg = frame / FPS;
  const t = tg - INTRO_S; // interview time
  const at = (sec: number) => Math.round(sec * FPS);

  return (
    <AbsoluteFill style={{backgroundColor: C.navy, fontFamily: FONT}}>
      {/* footage */}
      <Sequence from={at(INTRO_S)} durationInFrames={at(INTERVIEW_S)}>
        <Camera t={t} />
      </Sequence>

      {/* overlays during interview */}
      {t > 0 && t < INTERVIEW_S && (
        <AbsoluteFill>
          <LowerThird t={t} inT={1.4} outT={4.6} name="Рустамов Шохруз" role="Ученик 11 «В» класса · школа №1" side="left" />
          <LowerThird t={t} inT={13.8} outT={18.0} name="Ведущая" role="Интервью · Ученический Кенгаш" side="right" />
          {PANELS.map((p, i) => (
            <Panel key={i} t={t} {...p} />
          ))}
          {QUESTIONS.map((q) => (
            <Question key={q.num} t={t} {...q} />
          ))}
          <Confetti t={t} t0={91.6} />
          <Subtitles t={t} />
        </AbsoluteFill>
      )}

      <Intro tg={tg} />
      <Outro tg={tg} />

      {/* ------------- audio ------------- */}
      <Sequence from={at(INTRO_S)}>
        <Audio src={staticFile('voice.m4a')} />
      </Sequence>
      <Audio
        src={staticFile('intro_music.mp3')}
        volume={(f) => interpolate(f / FPS, [0, 0.3, 3.6, 5.2], [0, 0.7, 0.55, 0], clamp)}
      />
      <Sequence from={at(INTRO_S - 0.3)} durationInFrames={at(1.5)}>
        <Audio src={staticFile('whoosh.mp3')} volume={0.6} />
      </Sequence>
      {POPS.map((p, i) => (
        <Sequence key={i} from={at(INTRO_S + p)} durationInFrames={at(0.6)}>
          <Audio src={staticFile('pop.mp3')} volume={0.18} />
        </Sequence>
      ))}
      <Sequence from={at(OUTRO_START_S - 0.2)} durationInFrames={at(1.5)}>
        <Audio src={staticFile('whoosh.mp3')} volume={0.5} />
      </Sequence>
      <Sequence from={at(OUTRO_START_S - 0.5)}>
        <Audio
          src={staticFile('outro_music.mp3')}
          volume={(f) => interpolate(f / FPS, [0, 1, OUTRO_S - 0.6, OUTRO_S + 0.5], [0, 0.6, 0.55, 0], clamp)}
        />
      </Sequence>
    </AbsoluteFill>
  );
};
