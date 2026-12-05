// Full-screen 2D explainer scenes that cut in while the guest answers.
// All times are in "interview time" (seconds from the start of the trimmed footage).
import React from 'react';
import {AbsoluteFill, Easing, interpolate, random, spring} from 'remotion';
import {C, clamp, ease, Icon} from './common';

const FPS = 30;
const sp = (t: number, at: number, damping = 12, mass = 0.8) =>
  t < at ? 0 : spring({frame: Math.round((t - at) * FPS), fps: FPS, config: {damping, mass}});
const lin = (t: number, a: number, b: number, from: number, to: number, e = ease) =>
  interpolate(t, [a, b], [from, to], {...clamp, easing: e});

// ---------------------------------------------------------------- palette for illustrations
const P = {
  sky1: '#E6F3FC',
  sky2: '#FFF5E6',
  ground: '#CFE3D3',
  ground2: '#B9D6BF',
  ink: '#1D2B4F',
  skin: '#D9A27B',
  skin2: '#C68B63',
  skin3: '#E8B992',
  hair: '#1B1B22',
  hair2: '#5A3A22',
  guestShirt: '#2E2E38',
  guestPants: '#1F2A44',
  coral: '#FF7A6B',
  teal: '#22B5A6',
  purple: '#7B6CF6',
  gold: '#F6B93B',
  silver: '#C9D3DE',
  bronze: '#D69A64',
};

// ---------------------------------------------------------------- 2D person
type Pose = {lA: number; lB: number; aL: number; aR: number; bob: number};
const idle = (t: number, seed = 0): Pose => {
  const b = Math.sin(t * 2.4 + seed);
  return {lA: 2, lB: -2, aL: 6 + b * 2, aR: -6 - b * 2, bob: b * 2};
};
const walk = (t: number, seed = 0): Pose => {
  const ph = Math.sin(t * Math.PI * 2 * 1.9 + seed);
  return {lA: ph * 26, lB: -ph * 26, aL: -ph * 24, aR: -ph * 24, bob: -Math.abs(ph) * 8};
};
const cheer = (t: number, seed = 0): Pose => {
  const w = Math.sin(t * 12 + seed);
  return {lA: 4, lB: -4, aL: 150 + w * 14, aR: -150 + w * 14, bob: -Math.abs(Math.sin(t * 6 + seed)) * 16};
};
const talk = (t: number, seed = 0): Pose => {
  const w = Math.sin(t * 5 + seed);
  return {lA: 2, lB: -2, aL: 8, aR: -70 + w * 22, bob: Math.sin(t * 2.4) * 2};
};
const wave = (t: number, seed = 0): Pose => {
  const w = Math.sin(t * 10 + seed);
  return {lA: 2, lB: -2, aL: 8, aR: -155 + w * 20, bob: 0};
};
const mix = (a: Pose, b: Pose, k: number): Pose => ({
  lA: a.lA + (b.lA - a.lA) * k,
  lB: a.lB + (b.lB - a.lB) * k,
  aL: a.aL + (b.aL - a.aL) * k,
  aR: a.aR + (b.aR - a.aR) * k,
  bob: a.bob + (b.bob - a.bob) * k,
});

type Look = {shirt: string; pants: string; skin: string; hair: string; long?: boolean; tie?: string; jacket?: string};
const GUEST: Look = {shirt: P.guestShirt, pants: P.guestPants, skin: P.skin, hair: P.hair};
const KID: Look = {shirt: '#3D8BFF', pants: P.guestPants, skin: P.skin, hair: P.hair};
const F1: Look = {shirt: P.coral, pants: '#33415C', skin: P.skin3, hair: P.hair2, long: true};
const F2: Look = {shirt: P.teal, pants: '#2B3550', skin: P.skin2, hair: P.hair};
const F3: Look = {shirt: P.purple, pants: '#33415C', skin: P.skin, hair: P.hair, long: true};
const MIN1: Look = {shirt: '#FFFFFF', pants: '#1D2440', skin: P.skin2, hair: '#3A3A3A', jacket: '#24305E', tie: P.coral};
const MIN2: Look = {shirt: '#FFFFFF', pants: '#2B2B2B', skin: P.skin3, hair: '#6B6B6B', jacket: '#3B3F4A', tie: P.teal};

const Person: React.FC<{x: number; y: number; s?: number; look: Look; pose: Pose; face?: number}> = ({
  x,
  y,
  s = 1,
  look,
  pose,
  face = 0,
}) => {
  const limb = {strokeLinecap: 'round' as const, fill: 'none'};
  const top = look.jacket ?? look.shirt;
  return (
    <g transform={`translate(${x},${y + pose.bob * s}) scale(${s})`}>
      {/* shadow */}
      <ellipse cx={0} cy={4 - pose.bob} rx={60} ry={10} fill="rgba(0,0,0,0.12)" />
      {look.long && <circle cx={0} cy={-322} r={52} fill={look.hair} />}
      {/* legs */}
      {[
        [-20, pose.lA],
        [20, pose.lB],
      ].map(([lx, a], i) => (
        <g key={i} transform={`rotate(${a},${lx},-150)`}>
          <line x1={lx} y1={-150} x2={lx} y2={-12} stroke={look.pants} strokeWidth={30} {...limb} />
          <ellipse cx={lx + 6} cy={-6} rx={22} ry={11} fill={P.ink} />
        </g>
      ))}
      {/* body */}
      <rect x={-52} y={-290} width={104} height={160} rx={42} fill={top} />
      {look.jacket && (
        <>
          <path d="M-18,-288 L0,-230 L18,-288 Z" fill={look.shirt} />
          <path d="M-6,-276 L0,-222 L6,-276 Z" fill={look.tie} />
        </>
      )}
      {/* arms */}
      {[
        [-50, pose.aL],
        [50, pose.aR],
      ].map(([ax, a], i) => (
        <g key={i} transform={`rotate(${a},${ax},-268)`}>
          <line x1={ax} y1={-268} x2={ax} y2={-160} stroke={top} strokeWidth={26} {...limb} />
          <circle cx={ax} cy={-150} r={15} fill={look.skin} />
        </g>
      ))}
      {/* head */}
      <rect x={-12} y={-305} width={24} height={22} fill={look.skin} />
      <circle cx={0} cy={-340} r={48} fill={look.skin} />
      <path d={`M-49,-342 A49,49 0 0 1 49,-342 Q30,-372 0,-366 Q-30,-370 -49,-342 Z`} fill={look.hair} />
      <path d={`M-49,-342 Q-20,-330 4,-376 Q30,-350 49,-342 A49,49 0 0 0 -49,-342 Z`} fill={look.hair} />
      <circle cx={-16 + face} cy={-336} r={5.5} fill={P.ink} />
      <circle cx={16 + face} cy={-336} r={5.5} fill={P.ink} />
      <path d={`M${-13 + face},-316 Q${face},-305 ${13 + face},-316`} stroke={P.ink} strokeWidth={4} fill="none" strokeLinecap="round" />
      <circle cx={-30 + face} cy={-320} r={7} fill="#FF8C8C" opacity={0.35} />
      <circle cx={30 + face} cy={-320} r={7} fill="#FF8C8C" opacity={0.35} />
    </g>
  );
};

// ---------------------------------------------------------------- props / objects
const Ground: React.FC<{y?: number}> = ({y = 830}) => (
  <>
    <rect x={0} y={y} width={1920} height={1080 - y} fill={P.ground} />
    <rect x={0} y={y} width={1920} height={14} fill={P.ground2} />
  </>
);

const Badge: React.FC<{x: number; y: number; k: number; icon: string; color?: string; r?: number}> = ({
  x,
  y,
  k,
  icon,
  color = C.cyan,
  r = 56,
}) =>
  k <= 0 ? null : (
    <g transform={`translate(${x},${y}) scale(${k})`}>
      <circle r={r + 8} fill="white" opacity={0.9} />
      <circle r={r} fill={color} />
      <foreignObject x={-r * 0.62} y={-r * 0.62} width={r * 1.24} height={r * 1.24}>
        <Icon name={icon} size={r * 1.24} color="white" />
      </foreignObject>
    </g>
  );

const Label: React.FC<{x: number; y: number; k: number; text: string; bg?: string; size?: number; color?: string}> = ({
  x,
  y,
  k,
  text,
  bg = P.ink,
  size = 40,
  color = 'white',
}) => {
  if (k <= 0) return null;
  const w = text.length * size * 0.62 + 50;
  return (
    <g transform={`translate(${x},${y}) scale(${k})`}>
      <rect x={-w / 2} y={-size * 0.95} width={w} height={size * 1.9} rx={size * 0.95} fill={bg} />
      <text x={0} y={size * 0.36} textAnchor="middle" fontSize={size} fontWeight={800} fill={color} fontFamily="Inter">
        {text}
      </text>
    </g>
  );
};

const Medal: React.FC<{x: number; y: number; k: number; color: string; n: string}> = ({x, y, k, color, n}) =>
  k <= 0 ? null : (
    <g transform={`translate(${x},${y}) scale(${k})`}>
      <path d="M-26,-70 L-8,-10 L8,-10 L-10,-70 Z" fill={P.coral} />
      <path d="M26,-70 L8,-10 L-8,-10 L10,-70 Z" fill="#3D8BFF" />
      <circle cx={0} cy={18} r={36} fill={color} stroke="white" strokeWidth={5} />
      <text x={0} y={33} textAnchor="middle" fontSize={42} fontWeight={900} fill="white" fontFamily="Inter">
        {n}
      </text>
    </g>
  );

const Trophy: React.FC<{x: number; y: number; k: number; color?: string}> = ({x, y, k, color = P.gold}) =>
  k <= 0 ? null : (
    <g transform={`translate(${x},${y}) scale(${k})`}>
      <path d="M-46,-120 h92 v34 a46,46 0 0 1 -92,0 z" fill={color} />
      <path d="M-46,-110 h-22 a24,24 0 0 0 24,34 M46,-110 h22 a24,24 0 0 1 -24,34" stroke={color} strokeWidth={9} fill="none" />
      <rect x={-9} y={-42} width={18} height={26} fill={color} />
      <rect x={-34} y={-18} width={68} height={18} rx={4} fill={P.ink} />
      <path d="M-14,-104 l8,0 l-4,30z" fill="white" opacity={0.45} />
    </g>
  );

const Bubble: React.FC<{x: number; y: number; k: number; icon: string; color?: string; flip?: boolean}> = ({
  x,
  y,
  k,
  icon,
  color = 'white',
  flip,
}) =>
  k <= 0 ? null : (
    <g transform={`translate(${x},${y}) scale(${(flip ? -1 : 1) * k},${k})`}>
      <rect x={-75} y={-60} width={150} height={110} rx={34} fill={color} stroke={P.ink} strokeWidth={5} />
      <path d="M-30,48 L-52,84 L0,48" fill={color} stroke={P.ink} strokeWidth={5} strokeLinejoin="round" />
      <rect x={-34} y={40} width={36} height={14} fill={color} />
      <g transform={`scale(${flip ? -1 : 1},1)`}>
        <foreignObject x={-36} y={-42} width={72} height={72}>
          <Icon name={icon} size={72} color={P.ink} />
        </foreignObject>
      </g>
    </g>
  );

const Confetti: React.FC<{t: number; t0: number; x?: number; w?: number; n?: number}> = ({t, t0, x = 0, w = 1920, n = 70}) => {
  const dt = t - t0;
  if (dt < 0 || dt > 4) return null;
  const cols = [P.gold, C.cyan, P.coral, P.teal, P.purple];
  return (
    <>
      {new Array(n).fill(0).map((_, i) => {
        const vx = (random(`cx${i}`) - 0.5) * 900;
        const vy = -700 - 500 * random(`cy${i}`);
        const px = x + w / 2 + vx * dt;
        const py = 700 + vy * dt + 900 * dt * dt;
        return (
          <rect
            key={i}
            x={px}
            y={py}
            width={14}
            height={22}
            rx={3}
            fill={cols[i % cols.length]}
            transform={`rotate(${dt * 500 * (random(`cr${i}`) - 0.5)},${px},${py})`}
            opacity={lin(dt, 2.8, 4, 1, 0)}
          />
        );
      })}
    </>
  );
};

const Sun: React.FC<{t: number}> = ({t}) => (
  <g transform={`translate(1700,170) rotate(${t * 12})`}>
    {new Array(10).fill(0).map((_, i) => (
      <rect key={i} x={-6} y={-112} width={12} height={30} rx={6} fill="#FFD36B" transform={`rotate(${i * 36})`} />
    ))}
    <circle r={70} fill="#FFD36B" />
  </g>
);

const Cloud: React.FC<{x: number; y: number; s?: number}> = ({x, y, s = 1}) => (
  <g transform={`translate(${x},${y}) scale(${s})`} fill="white" opacity={0.95}>
    <circle cx={-60} cy={0} r={40} />
    <circle cx={0} cy={-25} r={55} />
    <circle cx={60} cy={0} r={42} />
    <rect x={-100} y={0} width={200} height={40} rx={20} />
  </g>
);

const Building: React.FC<{x: number; y: number; k: number; sign?: string}> = ({x, y, k, sign}) => {
  if (k <= 0) return null;
  return (
    <g transform={`translate(${x},${y}) scale(1,${k})`}>
      <rect x={-210} y={-430} width={420} height={430} rx={10} fill="#3C5A99" />
      <rect x={-230} y={-450} width={460} height={34} rx={8} fill={P.ink} />
      {new Array(4).fill(0).map((_, r) =>
        new Array(5).fill(0).map((__, c) => (
          <rect key={`${r}-${c}`} x={-180 + c * 74} y={-390 + r * 80} width={50} height={52} rx={6} fill="#A9D8FF" />
        )),
      )}
      <rect x={-45} y={-90} width={90} height={90} rx={6} fill={P.gold} />
      {sign && (
        <g transform={`translate(0,-500)`}>
          <rect x={-220} y={-40} width={440} height={70} rx={14} fill={C.gold} />
          <text x={0} y={10} textAnchor="middle" fontSize={36} fontWeight={900} fill={P.ink} fontFamily="Inter">
            {sign}
          </text>
        </g>
      )}
    </g>
  );
};

const Calendar: React.FC<{x: number; y: number; s?: number; top: string; big: string; k?: number}> = ({
  x,
  y,
  s = 1,
  top,
  big,
  k = 1,
}) =>
  k <= 0 ? null : (
    <g transform={`translate(${x},${y}) scale(${s * k})`}>
      <rect x={-160} y={-170} width={320} height={340} rx={28} fill="white" stroke={P.ink} strokeWidth={6} />
      <path d="M-160,-110 v-32 a28,28 0 0 1 28,-28 h264 a28,28 0 0 1 28,28 v32 z" fill={P.coral} stroke={P.ink} strokeWidth={6} />
      <rect x={-100} y={-200} width={20} height={56} rx={10} fill={P.ink} />
      <rect x={80} y={-200} width={20} height={56} rx={10} fill={P.ink} />
      <text x={0} y={-124} textAnchor="middle" fontSize={34} fontWeight={800} fill="white" fontFamily="Inter">
        {top}
      </text>
      <text x={0} y={70} textAnchor="middle" fontSize={130} fontWeight={900} fill={P.ink} fontFamily="Inter">
        {big}
      </text>
    </g>
  );

// ---------------------------------------------------------------- scene backgrounds
const Sky: React.FC<{children?: React.ReactNode; t: number; sun?: boolean}> = ({children, t, sun = true}) => (
  <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute'}}>
    <defs>
      <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor={P.sky1} />
        <stop offset="1" stopColor={P.sky2} />
      </linearGradient>
    </defs>
    <rect width={1920} height={1080} fill="url(#sky)" />
    {sun && <Sun t={t} />}
    <Cloud x={300 + ((t * 18) % 2200) - 200} y={170} s={0.9} />
    <Cloud x={1100 + ((t * 10) % 2200) - 600} y={260} s={0.6} />
    {children}
  </svg>
);

const Room: React.FC<{children?: React.ReactNode}> = ({children}) => (
  <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute'}}>
    <rect width={1920} height={1080} fill="#F3EEE6" />
    <rect y={0} width={1920} height={60} fill="#E6DED2" />
    <rect y={800} width={1920} height={280} fill="#D9C7AE" />
    <rect y={800} width={1920} height={12} fill="#C7B297" />
    {children}
  </svg>
);

const Chip: React.FC<{t: number; inT: number; text: string}> = ({t, inT, text}) => {
  const k = sp(t, inT + 0.25, 14);
  return (
    <div
      style={{
        position: 'absolute',
        top: 60,
        left: 70,
        padding: '14px 30px',
        borderRadius: 40,
        background: P.ink,
        color: 'white',
        fontSize: 38,
        fontWeight: 800,
        transform: `scale(${k})`,
        transformOrigin: 'left center',
        boxShadow: '0 8px 24px rgba(0,0,0,0.18)',
      }}
    >
      {text}
    </div>
  );
};

// ---------------------------------------------------------------- the scenes
type SceneProps = {t: number};

// A1 — "Путь начался полгода назад … конкурсы, мероприятия"
const MONTHS = ['Декабрь', 'Ноябрь', 'Октябрь', 'Сентябрь', 'Август', 'Июль', 'Июнь'];
const SceneStart: React.FC<SceneProps> = ({t}) => {
  const mi = Math.floor(lin(t, 24.9, 26.3, 0, 6.99, Easing.linear));
  const calK = sp(t, 24.7, 13);
  const gx = lin(t, 24.9, 27.2, 2100, 1300, Easing.out(Easing.quad));
  const walking = t < 27.2;
  const pose = t > 29.0 ? cheer(t) : walking ? walk(t) : idle(t);
  const icons = [
    {at: 27.0, icon: 'trophy', color: P.gold, x: 1080, y: 360},
    {at: 27.6, icon: 'star', color: P.coral, x: 1300, y: 260},
    {at: 28.2, icon: 'mic', color: P.teal, x: 1520, y: 360},
    {at: 28.9, icon: 'flag', color: P.purple, x: 1640, y: 540},
  ];
  return (
    <>
      <Sky t={t}>
        <Ground />
        <Calendar x={520} y={470} s={1.15} k={calK} top={MONTHS[mi]} big={mi === 0 ? '0' : `−${mi}`} />
        <Label x={520} y={760} k={sp(t, 26.4)} text="≈ полгода назад" bg={P.coral} />
        {icons.map((ic) => (
          <Badge key={ic.icon} x={ic.x} y={ic.y + Math.sin(t * 3 + ic.x) * 6} k={sp(t, ic.at, 9)} icon={ic.icon} color={ic.color} />
        ))}
        <Person x={gx} y={830} look={GUEST} pose={pose} face={walking ? -6 : 0} />
      </Sky>
      <Chip t={t} inT={24.6} text="Начало пути" />
    </>
  );
};

// A2 — "дебаты, где я стал ментором … спикера и дебатера"
const Lectern: React.FC<{x: number; color: string}> = ({x, color}) => (
  <g transform={`translate(${x},830)`}>
    <path d="M-110,-260 L110,-260 L80,0 L-80,0 Z" fill={color} />
    <rect x={-125} y={-280} width={250} height={30} rx={8} fill={P.ink} />
    <circle cx={0} cy={-150} r={34} fill="white" opacity={0.85} />
    <line x1={60} y1={-280} x2={30} y2={-350} stroke={P.ink} strokeWidth={7} />
    <rect x={14} y={-372} width={28} height={36} rx={12} fill={P.ink} />
  </g>
);
const SceneDebate: React.FC<SceneProps> = ({t}) => {
  const guestTalk = Math.floor((t - 30) / 0.9) % 2 === 0;
  return (
    <>
      <Room>
        {/* stage */}
        <rect x={250} y={760} width={1420} height={70} rx={12} fill="#9C6B4E" />
        <Person x={560} y={760} s={1.2} look={GUEST} pose={guestTalk ? talk(t) : idle(t)} face={8} />
        <Person x={1360} y={760} s={1.2} look={F2} pose={!guestTalk ? talk(t, 1) : idle(t, 1)} face={-8} />
        <Lectern x={560} color={C.cyan} />
        <Lectern x={1360} color={P.coral} />
        {[30.1, 31.9, 33.7].map((a) => (
          <Bubble key={a} x={780} y={280} k={t >= a && t < a + 0.9 ? sp(t, a, 10) : 0} icon="bolt" />
        ))}
        {[31.0, 32.8, 34.6].map((a) => (
          <Bubble key={a} x={1140} y={280} k={t >= a && t < a + 0.9 ? sp(t, a, 10) : 0} icon="chat" flip />
        ))}
        {/* audience */}
        {new Array(11).fill(0).map((_, i) => (
          <g key={i} transform={`translate(${130 + i * 165},${1010 + Math.sin(t * 4 + i) * 5})`}>
            <rect x={-55} y={-40} width={110} height={120} rx={40} fill={[P.purple, P.teal, P.coral, '#3D8BFF'][i % 4]} />
            <circle cx={0} cy={-80} r={44} fill={[P.skin, P.skin2, P.skin3][i % 3]} />
            <path d="M-45,-85 A45,45 0 0 1 45,-85 Q0,-112 -45,-85Z" fill={P.hair} />
          </g>
        ))}
        <Label x={560} y={180} k={sp(t, 31.7, 9)} text="МЕНТОР" bg={P.gold} color={P.ink} size={44} />
        <Badge x={330} y={330} k={sp(t, 34.3, 9)} icon="mic" color={P.teal} r={50} />
        <Badge x={330} y={480} k={sp(t, 34.9, 9)} icon="chat" color={P.purple} r={50} />
      </Room>
      <Chip t={t} inT={29.8} text="Дебаты" />
    </>
  );
};

// A3 — "появились новые друзья, через которых я узнал про Келажак маркази"
const SceneFriends: React.FC<SceneProps> = ({t}) => {
  const arrive = (from: number, to: number, a: number) => lin(t, a, a + 1.3, from, to, Easing.out(Easing.quad));
  const happy = t > 40.0;
  const pf = (a: number, seed: number) => (happy ? cheer(t, seed) : t < a + 1.3 ? walk(t, seed) : t > 37.9 ? wave(t, seed) : idle(t, seed));
  const bK = lin(t, 39.2, 39.8, 0, 1, Easing.out(Easing.back(1.4)));
  const dash = lin(t, 39.7, 40.5, 0, 1);
  return (
    <>
      <Sky t={t}>
        <Ground />
        <Building x={1540} y={830} k={bK} sign="Келажак маркази" />
        <path
          d="M900,700 C1050,560 1200,560 1320,650"
          stroke={P.ink}
          strokeWidth={8}
          strokeDasharray="20 18"
          fill="none"
          strokeLinecap="round"
          pathLength={1}
          style={{strokeDasharray: `${dash} 1`}}
        />
        <Person x={arrive(-300, 260, 36.9)} y={830} look={F3} pose={pf(36.9, 3)} s={0.95} />
        <Person x={arrive(-200, 480, 36.3)} y={830} look={F1} pose={pf(36.3, 1)} s={0.95} />
        <Person x={700} y={830} look={GUEST} pose={happy ? cheer(t) : idle(t)} />
        <Person x={arrive(2200, 920, 36.6)} y={830} look={F2} pose={pf(36.6, 2)} s={0.95} face={-6} />
        {[0, 1, 2].map((i) => (
          <g key={i} transform={`translate(${380 + i * 240},${420 - (t - 38) * 30}) scale(${sp(t, 38.0 + i * 0.15, 9)})`} opacity={lin(t, 38.8, 39.4, 1, 0)}>
            <foreignObject x={-30} y={-30} width={60} height={60}>
              <Icon name="heart" size={60} color={P.coral} />
            </foreignObject>
          </g>
        ))}
        <Badge x={700} y={330} k={sp(t, 39.0, 8)} icon="bulb" color={P.gold} r={60} />
      </Sky>
      <Chip t={t} inT={36.1} text="Новые друзья" />
    </>
  );
};

// B1 — "в детстве были много соревнований … занимал первые места"
const Podium: React.FC<{x: number; y: number}> = ({x, y}) => (
  <g transform={`translate(${x},${y})`}>
    <rect x={-330} y={-150} width={220} height={150} fill={P.silver} />
    <rect x={-110} y={-240} width={220} height={240} fill={P.gold} />
    <rect x={110} y={-100} width={220} height={100} fill={P.bronze} />
    {[
      [-220, -150, '2'],
      [0, -240, '1'],
      [220, -100, '3'],
    ].map(([px, py, n]) => (
      <text key={n as string} x={px as number} y={(py as number) + 90} textAnchor="middle" fontSize={80} fontWeight={900} fill="white" fontFamily="Inter">
        {n}
      </text>
    ))}
  </g>
);
const SceneChildhood: React.FC<SceneProps> = ({t}) => {
  const walkIn = lin(t, 46.2, 47.6, -200, 820, Easing.out(Easing.quad));
  const jump = t >= 47.7 ? lin(t, 47.7, 48.4, 0, 1, Easing.inOut(Easing.quad)) : 0;
  const kx = walkIn + (960 - 820) * jump;
  const ky = 830 - 240 * jump - Math.sin(jump * Math.PI) * 160;
  const onTop = jump >= 1;
  const kp = t > 50.2 ? cheer(t) : t < 47.6 ? walk(t) : idle(t);
  const medalY = lin(t, 50.0, 50.5, -200, ky - 175 * 0.75, Easing.out(Easing.bounce));
  return (
    <>
      <Sky t={t}>
        <Ground />
        <Podium x={960} y={830} />
        <Person x={740} y={680} s={0.72} look={F2} pose={idle(t, 2)} />
        <Person x={1180} y={730} s={0.72} look={F1} pose={idle(t, 4)} />
        <Person x={kx} y={ky} s={0.75} look={KID} pose={onTop ? kp : t < 47.6 ? kp : idle(t)} />
        {t >= 50.0 && <Medal x={kx} y={medalY} k={1} color={P.gold} n="1" />}
        {/* trophy shelf */}
        <rect x={1460} y={560} width={400} height={20} rx={6} fill="#9C6B4E" />
        <rect x={1460} y={380} width={400} height={20} rx={6} fill="#9C6B4E" />
        <Trophy x={1560} y={380} k={sp(t, 52.6, 9)} />
        <Trophy x={1760} y={380} k={sp(t, 53.6, 9)} />
        <Trophy x={1660} y={560} k={sp(t, 54.6, 9)} />
        {/* stars on the left */}
        {[0, 1, 2].map((i) => (
          <Badge key={i} x={220 + (i % 2) * 150} y={330 + i * 150} k={sp(t, 52.6 + i, 9)} icon="star" color={P.gold} r={46} />
        ))}
        <Confetti t={t} t0={55.1} />
      </Sky>
      <Chip t={t} inT={46.0} text="С детства" />
    </>
  );
};

// B2 — "этот опыт мне помог … где я занял второе место"
const STEPS = 5;
const SceneStairs: React.FC<SceneProps> = ({t}) => {
  const step = (i: number) => ({x: 380 + i * 250, y: 830 - i * 62});
  const hop0 = 58.1;
  const hopDur = 0.72;
  const raw = Math.max(0, (t - hop0) / hopDur);
  const idx = Math.min(Math.floor(raw), STEPS);
  const frac = idx >= STEPS ? 0 : raw - idx;
  const a = step(Math.min(idx, STEPS));
  const b = step(Math.min(idx + 1, STEPS));
  const gx = a.x + (b.x - a.x) * frac;
  const gy = a.y + (b.y - a.y) * frac - Math.sin(frac * Math.PI) * 70;
  const top = idx >= STEPS;
  const icons = ['flag', 'star', 'mic', 'book', 'trophy'];
  return (
    <>
      <Sky t={t}>
        <Ground />
        {new Array(STEPS + 1).fill(0).map((_, i) => {
          const s = step(i);
          return (
            <g key={i}>
              <rect x={s.x - 125} y={s.y} width={250} height={830 - s.y + 2} fill={i === STEPS ? P.silver : '#7FA8D9'} />
              <rect x={s.x - 125} y={s.y} width={250} height={14} fill={P.ink} opacity={0.2} />
              {i < STEPS && i > 0 && (
                <foreignObject x={s.x - 30} y={s.y + 20} width={60} height={60}>
                  <Icon name={icons[i]} size={60} color="white" />
                </foreignObject>
              )}
            </g>
          );
        })}
        <text x={step(STEPS).x} y={step(STEPS).y + 120} textAnchor="middle" fontSize={110} fontWeight={900} fill="white" fontFamily="Inter">
          2
        </text>
        <Label x={760} y={470} k={sp(t, 57.9)} text="ОПЫТ" bg={C.cyan} size={46} />
        <Person x={gx} y={gy} look={GUEST} pose={top ? (t > 62.1 ? cheer(t) : idle(t)) : frac > 0 ? walk(t) : idle(t)} s={0.85} />
        <Medal x={step(STEPS).x - 230} y={step(STEPS).y - 300} k={sp(t, 62.0, 8)} color="#AEB9C6" n="2" />
        <Confetti t={t} t0={62.1} x={900} w={1000} n={50} />
      </Sky>
      <Chip t={t} inT={57.6} text="Опыт помог" />
    </>
  );
};

// C1 — "конкурс длился примерно четыре дня"
const SceneDays: React.FC<SceneProps> = ({t}) => (
  <>
    <Room>
      {[0, 1, 2, 3].map((i) => {
        const k = sp(t, 69.6 + i * 0.35, 10);
        const ck = sp(t, 70.9 + i * 0.3, 9);
        const x = 420 + i * 360;
        return (
          <g key={i}>
            <Calendar x={x} y={540} s={0.85} k={k} top={`День ${i + 1}`} big={String(i + 1)} />
            {ck > 0 && (
              <g transform={`translate(${x + 110},${400}) scale(${ck})`}>
                <circle r={46} fill={P.teal} stroke="white" strokeWidth={6} />
                <foreignObject x={-30} y={-30} width={60} height={60}>
                  <Icon name="check" size={60} color="white" />
                </foreignObject>
              </g>
            )}
          </g>
        );
      })}
    </Room>
    <Chip t={t} inT={69.4} text="4 дня конкурса" />
  </>
);

// C2a — "мы ехали в Келажак маркази, который находится в Ташкенте"
const Bus: React.FC<{x: number; t: number}> = ({x, t}) => (
  <g transform={`translate(${x},${830 + Math.sin(t * 20) * 2})`}>
    <rect x={-260} y={-230} width={520} height={190} rx={36} fill={P.gold} />
    <rect x={-260} y={-90} width={520} height={20} fill={P.coral} />
    {[0, 1, 2, 3].map((i) => (
      <g key={i}>
        <rect x={-230 + i * 115} y={-205} width={95} height={80} rx={14} fill="#BFE6FF" />
        <circle cx={-182 + i * 115} cy={-150 + Math.sin(t * 8 + i) * 3} r={22} fill={[P.skin, P.skin3, P.skin2, P.skin][i]} />
        <path
          d={`M${-205 + i * 115},-155 a23,23 0 0 1 46,0 q-23,-14 -46,0z`}
          transform={`translate(0,${Math.sin(t * 8 + i) * 3})`}
          fill={i === 3 ? P.hair2 : P.hair}
        />
      </g>
    ))}
    <rect x={235} y={-150} width={22} height={30} rx={6} fill="#FFF6B0" />
    {[-160, 160].map((wx) => (
      <g key={wx} transform={`translate(${wx},-40) rotate(${t * 600})`}>
        <circle r={44} fill={P.ink} />
        <circle r={18} fill="#9AA5B8" />
        <rect x={-3} y={-40} width={6} height={22} fill="#9AA5B8" />
      </g>
    ))}
  </g>
);
const SceneTrip: React.FC<SceneProps> = ({t}) => {
  const bx = lin(t, 72.7, 76.4, -400, 760, Easing.out(Easing.cubic));
  const pinY = lin(t, 79.3, 79.8, -100, 190, Easing.out(Easing.bounce));
  return (
    <>
      <Sky t={t}>
        {/* skyline */}
        {[
          [1300, 360],
          [1380, 470],
          [1470, 300],
          [1560, 520],
          [1650, 400],
          [1740, 340],
          [1830, 450],
        ].map(([x, h], i) => (
          <rect key={i} x={x - 40} y={830 - h} width={84} height={h} fill={i % 2 ? '#9DB7D8' : '#8AA8CF'} />
        ))}
        <Ground />
        <rect x={0} y={860} width={1920} height={90} fill="#4A5266" />
        {new Array(12).fill(0).map((_, i) => (
          <rect key={i} x={((i * 200 - t * 220) % 2400) + 2400 * (i * 200 - t * 220 < 0 ? 1 : 0) - 200} y={898} width={100} height={12} rx={6} fill="white" opacity={0.8} />
        ))}
        <Building x={1580} y={830} k={lin(t, 77.5, 78.1, 0, 1, Easing.out(Easing.back(1.4)))} sign="Келажак маркази" />
        <Bus x={bx} t={t < 76.4 ? t : 76.4} />
        {t >= 79.3 && (
          <g transform={`translate(1580,${pinY})`}>
            <path d="M0,60 C-50,0 -60,-30 -60,-60 A60,60 0 0 1 60,-60 C60,-30 50,0 0,60Z" fill={P.coral} stroke="white" strokeWidth={6} />
            <circle cx={0} cy={-60} r={22} fill="white" />
          </g>
        )}
        <Label x={1230} y={170} k={sp(t, 79.6, 10)} text="Ташкент" bg={P.ink} size={46} />
      </Sky>
      <Chip t={t} inT={72.6} text="Поездка в Ташкент" />
    </>
  );
};

// C2b — "виделись с министрами по IT и по образованию"
const SceneMinisters: React.FC<SceneProps> = ({t}) => (
  <>
    <Room>
      {/* flags on the wall */}
      <rect x={880} y={120} width={160} height={100} fill="#1EB5E8" />
      <rect x={880} y={186} width={160} height={34} fill="#3BB54A" />
      <rect x={880} y={180} width={160} height={8} fill="#E8473B" />
      <rect x={870} y={110} width={10} height={260} fill="#8A8F99" />
      <Person x={430} y={830} look={F1} pose={idle(t, 1)} s={0.9} />
      <Person x={640} y={830} look={GUEST} pose={t > 80.6 && t < 82 ? wave(t) : talk(t)} face={8} />
      <Person x={1250} y={830} look={MIN1} pose={t > 81.6 ? talk(t, 2) : idle(t, 2)} face={-8} />
      <Person x={1520} y={830} look={MIN2} pose={t > 82.9 ? talk(t, 3) : idle(t, 3)} face={-8} />
      {/* table */}
      <rect x={760} y={640} width={400} height={30} rx={8} fill="#8B5E3C" />
      <rect x={790} y={670} width={20} height={160} fill="#6E4A2F" />
      <rect x={1110} y={670} width={20} height={160} fill="#6E4A2F" />
      <Badge x={1250} y={330} k={sp(t, 81.6, 8)} icon="laptop" color={C.cyan} r={62} />
      <Badge x={1520} y={330} k={sp(t, 82.9, 8)} icon="cap" color={P.purple} r={62} />
      <Label x={1250} y={190} k={sp(t, 81.8, 10)} text="IT" bg={C.cyan} size={40} />
      <Label x={1520} y={190} k={sp(t, 83.1, 10)} text="Образование" bg={P.purple} size={36} />
    </Room>
    <Chip t={t} inT={80.2} text="Встреча с министрами" />
  </>
);

// C3 — "задания были довольно сложные, но все справились"
const SceneTasks: React.FC<SceneProps> = ({t}) => {
  const done = t > 88.2;
  return (
    <>
      <Room>
        <g transform={`translate(600,520) scale(${sp(t, 84.7, 12)})`}>
          <rect x={-260} y={-300} width={520} height={600} rx={30} fill="#B98A5E" />
          <rect x={-225} y={-260} width={450} height={530} rx={14} fill="white" />
          <rect x={-90} y={-320} width={180} height={60} rx={20} fill="#8A8F99" />
          {[0, 1, 2].map((i) => {
            const ck = sp(t, 86.0 + i * 1.0, 9);
            return (
              <g key={i} transform={`translate(0,${-150 + i * 150})`}>
                <rect x={-190} y={-45} width={90} height={90} rx={16} fill="none" stroke={P.ink} strokeWidth={7} />
                {ck > 0 && (
                  <path d="M-172,0 l25,25 l50,-55" stroke={P.teal} strokeWidth={14} fill="none" strokeLinecap="round" strokeLinejoin="round" transform={`scale(${ck})`} style={{transformOrigin: '-145px 0px'}} />
                )}
                <foreignObject x={-60} y={-35} width={70} height={70}>
                  <Icon name="puzzle" size={70} color={[P.coral, P.purple, C.cyan][i]} />
                </foreignObject>
                <rect x={30} y={-14} width={160} height={28} rx={14} fill="#DCE3EC" />
              </g>
            );
          })}
        </g>
        <Person x={1150} y={830} look={F2} pose={done ? cheer(t, 2) : idle(t, 2)} s={0.9} />
        <Person x={1400} y={830} look={GUEST} pose={done ? cheer(t) : idle(t)} />
        <Person x={1650} y={830} look={F3} pose={done ? cheer(t, 4) : idle(t, 4)} s={0.9} face={-6} />
        {!done && (
          <g transform={`translate(1400,330) scale(${sp(t, 85.0, 10)})`}>
            <text textAnchor="middle" fontSize={120} fontWeight={900} fill={P.ink} fontFamily="Inter">
              ?
            </text>
          </g>
        )}
        <Confetti t={t} t0={88.3} x={950} w={950} />
      </Room>
      <Chip t={t} inT={84.6} text="Сложные задания" />
    </>
  );
};

// ---------------------------------------------------------------- schedule + sound cues
export type Sfx = {at: number; src: string; vol: number};
type SceneDef = {inT: number; outT: number; Comp: React.FC<SceneProps>; sfx: Sfx[]};

const s = (at: number, src: string, vol = 0.45): Sfx => ({at, src, vol});
export const SCENES: SceneDef[] = [
  {
    inT: 24.6,
    outT: 29.8,
    Comp: SceneStart,
    sfx: [s(24.7, 'sfx_bubble.mp3'), s(24.9, 'sfx_flip.mp3', 0.5), s(26.4, 'sfx_bubble.mp3'), s(27.0, 'pop.mp3', 0.5), s(27.6, 'pop.mp3', 0.5), s(28.2, 'pop.mp3', 0.5), s(28.9, 'pop.mp3', 0.5), s(29.0, 'sfx_ding.mp3', 0.35)],
  },
  {
    inT: 29.8,
    outT: 36.1,
    Comp: SceneDebate,
    sfx: [s(30.1, 'sfx_bubble.mp3'), s(31.0, 'sfx_bubble.mp3'), s(31.7, 'sfx_ding.mp3', 0.45), s(31.9, 'sfx_bubble.mp3'), s(32.8, 'sfx_bubble.mp3'), s(33.7, 'sfx_bubble.mp3'), s(34.3, 'pop.mp3', 0.5), s(34.9, 'pop.mp3', 0.5)],
  },
  {
    inT: 36.1,
    outT: 40.9,
    Comp: SceneFriends,
    sfx: [s(36.3, 'sfx_step.mp3', 0.35), s(36.9, 'sfx_step.mp3', 0.35), s(38.0, 'pop.mp3', 0.45), s(39.0, 'sfx_ding.mp3', 0.45), s(39.2, 'sfx_riser.mp3', 0.45), s(40.0, 'sfx_cheer.mp3', 0.3)],
  },
  {
    inT: 46.0,
    outT: 57.6,
    Comp: SceneChildhood,
    sfx: [s(46.3, 'sfx_step.mp3', 0.35), s(47.7, 'sfx_boing.mp3', 0.5), s(50.0, 'sfx_ding.mp3', 0.5), s(52.6, 'pop.mp3', 0.5), s(53.6, 'pop.mp3', 0.5), s(54.6, 'pop.mp3', 0.5), s(55.1, 'sfx_cheer.mp3', 0.35)],
  },
  {
    inT: 57.6,
    outT: 63.4,
    Comp: SceneStairs,
    sfx: [
      ...[0, 1, 2, 3, 4].map((i) => s(58.1 + i * 0.72, 'sfx_step.mp3', 0.4)),
      s(62.0, 'sfx_ding.mp3', 0.5),
      s(62.1, 'sfx_cheer.mp3', 0.3),
    ],
  },
  {
    inT: 69.4,
    outT: 72.6,
    Comp: SceneDays,
    sfx: [...[0, 1, 2, 3].map((i) => s(69.6 + i * 0.35, 'pop.mp3', 0.45)), ...[0, 1, 2, 3].map((i) => s(70.9 + i * 0.3, 'sfx_tick.mp3', 0.45))],
  },
  {
    inT: 72.6,
    outT: 80.2,
    Comp: SceneTrip,
    sfx: [s(72.7, 'sfx_bus.mp3', 0.45), s(77.5, 'sfx_riser.mp3', 0.45), s(79.3, 'sfx_boing.mp3', 0.4)],
  },
  {
    inT: 80.2,
    outT: 84.6,
    Comp: SceneMinisters,
    sfx: [s(81.6, 'pop.mp3', 0.5), s(82.9, 'pop.mp3', 0.5)],
  },
  {
    inT: 84.6,
    outT: 89.8,
    Comp: SceneTasks,
    sfx: [s(85.0, 'sfx_bubble.mp3'), ...[0, 1, 2].map((i) => s(86.0 + i, 'sfx_tick.mp3', 0.5)), s(88.3, 'sfx_cheer.mp3', 0.35)],
  },
];

// transition sounds: whoosh when a scene opens or when we return to the footage
export const TRANSITION_SFX: Sfx[] = SCENES.flatMap((sc, i) => {
  const out: Sfx[] = [s(sc.inT - 0.15, 'whoosh.mp3', 0.45)];
  const next = SCENES[i + 1];
  if (!next || Math.abs(next.inT - sc.outT) > 0.01) out.push(s(sc.outT - 0.3, 'whoosh.mp3', 0.4));
  return out;
});

// ---------------------------------------------------------------- render layer (circle-wipe transitions)
const OPEN = 0.45;
export const SceneLayer: React.FC<{t: number}> = ({t}) => (
  <>
    {SCENES.map((sc, i) => {
      const next = SCENES[i + 1];
      const chained = next && Math.abs(next.inT - sc.outT) < 0.01;
      const end = chained ? sc.outT + OPEN : sc.outT;
      if (t < sc.inT || t > end) return null;
      const rIn = lin(t, sc.inT, sc.inT + OPEN, 0, 120, Easing.inOut(Easing.cubic));
      const rOut = chained ? 120 : lin(t, sc.outT - OPEN, sc.outT, 120, 0, Easing.inOut(Easing.cubic));
      const r = Math.min(rIn, rOut);
      const {Comp} = sc;
      return (
        <AbsoluteFill key={i} style={{clipPath: `circle(${r}% at 50% 50%)`}}>
          <Comp t={t} />
        </AbsoluteFill>
      );
    })}
  </>
);
