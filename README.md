# Cloud-

## Claude skills

`.claude/skills/` contains skills Claude Code picks up automatically when building websites:

| Skill | Library | What for |
|---|---|---|
| `gsap` | [GSAP](https://gsap.com) | Animations, timelines, ScrollTrigger, SplitText |
| `lenis` | [Lenis](https://github.com/darkroomengineering/lenis) | Smooth scrolling, synced with GSAP |
| `react-bits` | [React Bits](https://reactbits.dev) | Ready text effects, backgrounds, buttons |

## Сайт для донатов (`site/`)

Vite + React + Tailwind, анимации на GSAP, плавная прокрутка Lenis, компоненты React Bits (Aurora, SplitText, ShinyText, SpotlightCard).

Все тексты и реквизиты: `site/src/config.ts`.

```bash
cd site
npm install
npm run dev      # локально
npm run deploy   # пересобрать сайт в docs/ (его раздаёт GitHub Pages)
```

Сайт: https://sadr8882-dev.github.io/Cloud-/ (GitHub Pages, ветка `ccr-06b9e575-riqmsb`, папка `/docs`).
USDT TRC-20 считается автоматически из блокчейна; переводы на карту — вручную, поле `goal.raised` в `config.ts`.
