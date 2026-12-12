---
name: lenis
description: Use when a website needs smooth/inertial scrolling, smooth anchor scrolling, or scroll syncing with GSAP ScrollTrigger. Covers the `lenis` package (vanilla and lenis/react).
---

# Lenis — smooth scroll

## Install
```bash
npm i lenis
```
Always import the CSS: `import "lenis/dist/lenis.css";`

## Vanilla + GSAP ScrollTrigger (recommended setup)
```ts
import Lenis from "lenis";
import "lenis/dist/lenis.css";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
gsap.registerPlugin(ScrollTrigger);

const lenis = new Lenis({ lerp: 0.1, smoothWheel: true });
lenis.on("scroll", ScrollTrigger.update);
gsap.ticker.add((time) => lenis.raf(time * 1000));
gsap.ticker.lagSmoothing(0);
```

## Without GSAP
```ts
const lenis = new Lenis({ autoRaf: true });
```

## React / Next.js
```tsx
"use client";
import { ReactLenis, useLenis } from "lenis/react";
import "lenis/dist/lenis.css";

export function SmoothScroll({ children }: { children: React.ReactNode }) {
  return <ReactLenis root options={{ lerp: 0.1 }}>{children}</ReactLenis>;
}
```
With GSAP in React: pass `options={{ autoRaf: false }}`, get the instance via a ref (`lenisRef.current?.lenis`) and drive it from `gsap.ticker` as above.

## Rules
- Anchor links: `lenis.scrollTo("#section", { offset: -80 })`.
- Inner scrollable elements (modals, dropdowns): add `data-lenis-prevent`.
- Stop scrolling while a modal is open: `lenis.stop()` / `lenis.start()`.
- Respect `prefers-reduced-motion` — skip Lenis there.
- Don't combine with CSS `scroll-behavior: smooth` or GSAP ScrollSmoother.

Docs: https://github.com/darkroomengineering/lenis
