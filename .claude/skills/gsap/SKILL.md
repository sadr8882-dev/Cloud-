---
name: gsap
description: Use when building or editing a website/landing page that needs animation — entrance effects, scroll-triggered animations, timelines, pinned sections, text splitting, parallax. Covers GSAP 3 core, ScrollTrigger, SplitText and the @gsap/react useGSAP hook.
---

# GSAP — animations

GSAP 3 (`gsap`, all plugins are free incl. SplitText, ScrollSmoother, MorphSVG).

## Install
```bash
npm i gsap @gsap/react
```
Plain HTML: `<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>` plus `dist/ScrollTrigger.min.js`, `dist/SplitText.min.js`.

## Rules
- Register plugins once: `gsap.registerPlugin(ScrollTrigger, SplitText, useGSAP)`.
- In React always animate inside `useGSAP(() => {...}, { scope: ref })` — it cleans up automatically. Never raw `useEffect` without `ctx.revert()`.
- Animate only `transform`/`opacity` (`x`, `y`, `scale`, `rotation`, `autoAlpha`), not `top/left/width`.
- Use `gsap.timeline()` for sequences instead of chained delays.
- Use `gsap.matchMedia()` for responsive animations and `prefers-reduced-motion`.
- When Lenis is used, sync it with ScrollTrigger (see the `lenis` skill).

## React pattern
```tsx
"use client";
import { useRef } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";
import { useGSAP } from "@gsap/react";

gsap.registerPlugin(ScrollTrigger, SplitText, useGSAP);

export default function Hero() {
  const root = useRef<HTMLDivElement>(null);
  useGSAP(() => {
    const split = SplitText.create(".hero-title", { type: "words,chars" });
    gsap.timeline()
      .from(split.chars, { yPercent: 100, autoAlpha: 0, stagger: 0.02, duration: 0.8, ease: "power4.out" })
      .from(".hero-cta", { y: 20, autoAlpha: 0 }, "-=0.4");

    gsap.utils.toArray<HTMLElement>(".reveal").forEach((el) =>
      gsap.from(el, {
        y: 60, autoAlpha: 0, duration: 1, ease: "power3.out",
        scrollTrigger: { trigger: el, start: "top 85%" },
      })
    );

    gsap.to(".pin-panel", {
      xPercent: -100 * 2, ease: "none",
      scrollTrigger: { trigger: ".pin-wrap", pin: true, scrub: 1, end: "+=2000" },
    });
  }, { scope: root });

  return <div ref={root}>{/* ... */}</div>;
}
```

## Reduced motion
```ts
const mm = gsap.matchMedia();
mm.add("(prefers-reduced-motion: no-preference)", () => { /* animations */ });
```

Docs: https://gsap.com/docs/v3/
