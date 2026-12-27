---
name: react-bits
description: Use when building a React/Next.js site that needs ready-made animated UI — text effects (SplitText, BlurText, ShinyText, GradientText, DecryptedText), animated backgrounds (Aurora, Particles, Silk, Galaxy, Waves), interactive components and cursor/button effects. Prefer it over writing such effects from scratch.
---

# React Bits — ready animated components

Source: https://reactbits.dev (copy-in components, not an npm library). Each component comes in 4 variants: JS-CSS, JS-TW, TS-CSS, TS-TW.

## Add a component
Pick the variant matching the project (TypeScript? Tailwind?).

shadcn CLI:
```bash
npx shadcn@latest add @react-bits/SplitText-TS-TW
npx shadcn@latest add @react-bits/Aurora-TS-TW
```
or jsrepo:
```bash
npx jsrepo add https://reactbits.dev/ts/tailwind/TextAnimations/SplitText
```
The CLI copies the file into the project (e.g. `components/`) and installs its deps (`gsap`, `motion`, `ogl`, `three` etc). If the CLI is unavailable, copy the code from the component page on reactbits.dev.

## Categories
- **Text Animations**: SplitText, BlurText, ShinyText, GradientText, DecryptedText, ScrambledText, TextType, RotatingText, CountUp, ScrollReveal, ScrollFloat, FallingText.
- **Animations**: ClickSpark, Magnet, StarBorder, PixelTrail, SplashCursor, BlobCursor, FadeContent, AnimatedContent, GlareHover.
- **Components**: Dock, Masonry, CircularGallery, SpotlightCard, TiltedCard, InfiniteScroll, FlowingMenu, GlassSurface, CardSwap, Stepper.
- **Backgrounds**: Aurora, Particles, Silk, Galaxy, Waves, Threads, Iridescence, LiquidChrome, Beams, Hyperspeed, DotGrid, Orb.

## Usage
```tsx
import SplitText from "@/components/SplitText";
import Aurora from "@/components/Aurora";

<section className="relative h-screen">
  <div className="absolute inset-0 -z-10">
    <Aurora colorStops={["#3A29FF", "#FF94B4", "#FF3232"]} amplitude={1} />
  </div>
  <SplitText text="Hello, world" className="text-6xl font-bold" delay={50} splitType="chars" />
</section>
```

## Rules
- Components are `"use client"` — mark parents accordingly in Next.js App Router.
- WebGL backgrounds (Aurora, Silk, Galaxy…) are heavy: max 1 per viewport, lazy-load below the fold.
- Check each component's props on its reactbits.dev page; prop names differ between components.
- Works together with the `gsap` and `lenis` skills.
