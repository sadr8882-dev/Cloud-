import React from 'react';
import {Easing} from 'remotion';

// ---------------------------------------------------------------- theme
export const C = {
  navy: '#0A1A3A',
  navy2: '#12306B',
  cyan: '#2BC4F0',
  gold: '#F6B93B',
  white: '#FFFFFF',
};
export const FONT = 'Inter, "Inter Display", sans-serif';

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const ease = Easing.bezier(0.22, 1, 0.36, 1);

// ---------------------------------------------------------------- icons
export const Icon: React.FC<{name: string; size?: number; color?: string}> = ({name, size = 40, color = C.white}) => {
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
    laptop: (
      <>
        <rect {...p} x="4" y="5" width="16" height="11" rx="1.5" />
        <path {...p} d="M2 19h20" />
      </>
    ),
    bulb: (
      <>
        <path {...p} d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.8.8 1 1.5 1 2.5h6c0-1 .2-1.7 1-2.5A6 6 0 0 0 12 3z" />
      </>
    ),
    puzzle: <path {...p} d="M4 8h4a2 2 0 1 1 4 0h4v4a2 2 0 1 1 0 4v4h-4a2 2 0 1 0-4 0H4v-4a2 2 0 1 0 0-4z" />,
    cap: (
      <>
        <path {...p} d="M2 9l10-5 10 5-10 5z" />
        <path {...p} d="M6 11v5c3 2 9 2 12 0v-5M22 9v6" />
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

