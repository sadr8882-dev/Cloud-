---
name: awesome-design-md
description: Ready-made DESIGN.md design-system references for 84 well-known brands (Stripe, Linear, Vercel, Apple, Notion, Spotify, Tesla, Airbnb, Figma, Supabase and more). Use when the user wants a UI "in the style of" a brand, asks for design references, or a page needs a coherent visual system (colors, type, spacing, components) instead of a generic look.
---

# awesome-design-md

Source: https://github.com/VoltAgent/awesome-design-md (MIT, see LICENSE).

`design-md/<brand>/DESIGN.md` describes a brand's design system: palette, typography, spacing,
radii, components and tone. `design-md/<brand>/README.md` is a short summary.

## How to use

1. List brands: `ls <skill>/design-md`. Pick the one closest to what the user asked for
   (or ask the user if several fit equally).
2. Read `<skill>/design-md/<brand>/DESIGN.md` in full.
3. Copy it into the project root as `DESIGN.md` (unless the project already has one — then ask).
4. Build or restyle the UI so it follows that file: use its color tokens, type scale, spacing
   and component rules; do not invent a second system next to it.
5. Use these as inspiration for structure and feel, not to impersonate the brand: do not copy
   logos, trademarks or brand names into the user's product.
