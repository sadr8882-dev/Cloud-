import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Easing,
  Freeze,
  getInputProps,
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
import {C, FONT, clamp, ease, Icon} from './common';
import {SCENES, SceneLayer, TRANSITION_SFX} from './scenes';

// ---------------------------------------------------------------- timing
export const FPS = 30;
// render with --props='{"voice":false}' to get a version with effects and music only
const WITH_VOICE = (getInputProps() as {voice?: boolean}).voice !== false;
const INTRO_S = 4;
const INTERVIEW_S = 99.45; // length of trimmed footage
const OUTRO_S = 6;
const OUTRO_START_S = INTRO_S + INTERVIEW_S - 0.5; // outro overlaps the last 0.5 s
export const TOTAL_FRAMES = Math.round((OUTRO_START_S + OUTRO_S) * FPS);

type Word = {t: string; s: number; e: number};
type Cap = {t: string; s: number; e: number; sp: string; words: Word[]};
const captions = captionsRaw as Cap[];

// show/hide factor for an element living between inT and outT (seconds)
const useInOut = (t: number, inT: number, outT: number, dur = 0.45) => {
  const a = interpolate(t, [inT, inT + dur], [0, 1], {...clamp, easing: ease});
  const b = interpolate(t, [outT - dur * 0.8, outT], [1, 0], {...clamp, easing: Easing.in(Easing.cubic)});
  return Math.min(a, b);
};

// ---------------------------------------------------------------- camera (static wide shot)
const Camera: React.FC<{t: number}> = ({t}) => (
  <AbsoluteFill style={{overflow: 'hidden', backgroundColor: 'black'}}>
    {t < 1.05 ? (
      // the first second of the source still has the old TV wipe in it: hold a clean frame instead
      <Freeze frame={32}>
        <OffthreadVideo src={staticFile('interview.mp4')} muted style={{width: 1920, height: 1080}} />
      </Freeze>
    ) : (
      <OffthreadVideo src={staticFile('interview.mp4')} muted style={{width: 1920, height: 1080}} />
    )}
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 60%, rgba(0,0,0,0.3) 100%)'}} />
  </AbsoluteFill>
);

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
        const x0 = 1920 * random(`x${i}`);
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

const QUESTIONS = [
  {inT: 18.3, outT: 23.4, num: 1, text: 'Как начался твой путь в ученическом Кенгаше?'},
  {inT: 41.2, outT: 44.9, num: 2, text: 'Что помогло стать лидером на областном уровне?'},
  {inT: 64.0, outT: 69.2, num: 3, text: 'Как проходил республиканский этап конкурса?'},
];

// ---------------------------------------------------------------- achievement cards on the footage
type Ach = {at: number; icon: string; text: string; sub?: string; gold?: boolean};
type AchPanel = {inT: number; outT: number; title: string; items: Ach[]};
const ACH: AchPanel[] = [
  {
    inT: 28.6,
    outT: 41.0,
    title: 'Путь в Кенгаше',
    items: [
      {at: 28.9, icon: 'calendar', text: 'Старт полгода назад', sub: 'конкурсы и мероприятия'},
      {at: 34.8, icon: 'mic', text: 'Ментор в дебатах', sub: 'спикер и дебатер'},
      {at: 40.4, icon: 'people', text: 'Новые друзья', sub: '→ «Келажак маркази»', gold: true},
    ],
  },
  {
    inT: 52.3,
    outT: 63.7,
    title: 'Секрет лидерства',
    items: [
      {at: 52.6, icon: 'flag', text: 'Лидер с детства', sub: 'не первое соревнование'},
      {at: 53.9, icon: 'trophy', text: 'Первые места', sub: 'в детских соревнованиях'},
      {at: 56.0, icon: 'bolt', text: 'Опыт помог', sub: 'в новом конкурсе'},
      {at: 62.95, icon: 'star', text: '2 место', sub: 'республиканский этап', gold: true},
    ],
  },
  {
    inT: 72.5,
    outT: 90.5,
    title: 'Республиканский этап',
    items: [
      {at: 72.8, icon: 'calendar', text: '4 дня конкурса'},
      {at: 80.5, icon: 'pin', text: 'Ташкент', sub: '«Келажак маркази»'},
      {at: 84.7, icon: 'people', text: 'Встреча с министрами', sub: 'IT и образования'},
      {at: 89.65, icon: 'check', text: 'Сложные задания', sub: 'все справились', gold: true},
    ],
  },
  {
    inT: 91.4,
    outT: 98.6,
    title: 'Мы гордимся!',
    items: [
      {at: 91.7, icon: 'trophy', text: 'Новых побед', gold: true},
      {at: 94.6, icon: 'rocket', text: 'Интересных проектов'},
      {at: 96.8, icon: 'star', text: 'Больших успехов', sub: 'в будущем и в жизни'},
    ],
  },
];

const AchItem: React.FC<{t: number; it: Ach}> = ({t, it}) => {
  const {fps} = useVideoConfig();
  if (t < it.at) return null;
  const k = spring({frame: Math.round((t - it.at) * fps), fps, config: {damping: 14, mass: 0.7}});
  const ck = t < it.at + 0.35 ? 0 : spring({frame: Math.round((t - it.at - 0.35) * fps), fps, config: {damping: 9}});
  const acc = it.gold ? C.gold : C.cyan;
  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: 18,
        padding: '12px 18px',
        marginBottom: 12,
        borderRadius: 16,
        background: 'linear-gradient(135deg, rgba(10,26,58,0.93), rgba(18,48,107,0.88))',
        borderLeft: `6px solid ${acc}`,
        boxShadow: '0 10px 30px rgba(0,0,0,0.35)',
        transform: `translateY(${(1 - k) * 30}px) scale(${0.85 + 0.15 * k})`,
        opacity: k,
      }}
    >
      <div
        style={{
          width: 58,
          height: 58,
          minWidth: 58,
          borderRadius: 29,
          background: `${acc}22`,
          border: `2px solid ${acc}`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <Icon name={it.icon} size={32} color={acc} />
      </div>
      <div style={{flex: 1}}>
        <div style={{fontSize: 30, fontWeight: 700, color: C.white, lineHeight: 1.15}}>{it.text}</div>
        {it.sub && <div style={{fontSize: 22, fontWeight: 500, color: '#BFD7F5', marginTop: 4}}>{it.sub}</div>}
      </div>
      <div
        style={{
          width: 48,
          height: 48,
          minWidth: 48,
          borderRadius: 24,
          background: '#22B573',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          transform: `scale(${ck}) rotate(${(1 - ck) * -90}deg)`,
          boxShadow: '0 0 0 4px rgba(34,181,115,0.3)',
        }}
      >
        <Icon name="check" size={32} color="white" />
      </div>
    </div>
  );
};

const AchievementPanel: React.FC<{t: number; p: AchPanel}> = ({t, p}) => {
  const v = useInOut(t, p.inT, p.outT);
  if (v <= 0) return null;
  return (
    <div style={{position: 'absolute', top: 70, left: 620, width: 680, opacity: v, transform: `translateY(${(1 - v) * -30}px)`}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 14, marginBottom: 14}}>
        <div style={{width: 46, height: 6, borderRadius: 3, background: C.gold}} />
        <div style={{fontSize: 26, fontWeight: 800, letterSpacing: 4, color: C.white, textTransform: 'uppercase', textShadow: '0 2px 12px rgba(0,0,0,0.8)'}}>
          {p.title}
        </div>
      </div>
      {p.items.map((it, i) => (
        <AchItem key={i} t={t} it={it} />
      ))}
    </div>
  );
};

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
          <LowerThird t={t} inT={1.4} outT={4.6} name="Рустамов Шохруз" role="Ученик 11 «В» класса · школа №1" side="right" />
          <LowerThird t={t} inT={13.8} outT={18.0} name="Ведущая" role="Интервью · Ученический Кенгаш" side="left" />
          {ACH.map((p, i) => (
            <AchievementPanel key={i} t={t} p={p} />
          ))}
          <SceneLayer t={t} />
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
      {WITH_VOICE && (
        <Sequence from={at(INTRO_S)}>
          <Audio src={staticFile('voice.m4a')} />
        </Sequence>
      )}
      <Audio
        src={staticFile('intro_music.mp3')}
        volume={(f) => interpolate(f / FPS, [0, 0.3, 3.6, 5.2], [0, 0.7, 0.55, 0], clamp)}
      />
      <Sequence from={at(INTRO_S - 0.3)} durationInFrames={at(1.5)}>
        <Audio src={staticFile('whoosh.mp3')} volume={0.6} />
      </Sequence>
      {[
        ...SCENES.flatMap((sc) => sc.sfx),
        ...TRANSITION_SFX,
        ...QUESTIONS.map((q) => ({at: q.inT, src: 'sfx_bubble.mp3', vol: 0.5})),
        ...ACH.flatMap((p) => p.items.flatMap((it) => [
          {at: it.at, src: 'pop.mp3', vol: 0.5},
          {at: it.at + 0.35, src: it.gold ? 'sfx_ding.mp3' : 'sfx_tick.mp3', vol: 0.45},
        ])),
        {at: 1.4, src: 'whoosh.mp3', vol: 0.3},
        {at: 13.8, src: 'whoosh.mp3', vol: 0.3},
        {at: 90.3, src: 'sfx_applause.mp3', vol: 0.3},
        {at: 91.6, src: 'sfx_cheer.mp3', vol: 0.25},
      ].map((x, i) => (
        <Sequence key={i} from={at(INTRO_S + x.at)} durationInFrames={at(4.5)}>
          <Audio src={staticFile(x.src)} volume={x.vol} />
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
