# Claude Code skills

| Skill | Source | What it does |
| --- | --- | --- |
| `design-taste-frontend` | [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | Anti-slop frontend: art direction, references, browser check of the finished site |
| `web-design-guidelines` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | Reviews UI code against Vercel's Web Interface Guidelines |
| `awesome-design-md` | [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md) | 84 brand DESIGN.md references to drop into a project |
| `image-to-code` | [Leonxlnx/imagegen-skills](https://github.com/Leonxlnx/imagegen-skills) | Screenshot / mockup image to frontend code |
| `playwright-cli` | [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli) | Claude opens the site in a browser, clicks, takes screenshots. Needs `npm i -g @playwright/cli` |
| `anatomy` | [wheresryan22/anatomy](https://github.com/wheresryan22/anatomy) | Explains an idea as an interactive isometric machine (SVG/WebGL). Examples' PDFs removed to save space |
| `teach` | [mattpocock/skills](https://github.com/mattpocock/skills) | Personal tutor: lessons, cheat sheets, remembers progress. Call it as `/teach` |
| `marketing-psychology` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | 50+ psychology principles (loss aversion, pricing tricks) applied to marketing |
| `last30days` | [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill) | What people said about a topic in the last 30 days on Reddit, X, YouTube, TikTok. Needs python3 and node; more sources with optional API keys (SCRAPECREATORS_API_KEY etc.). Demo media in `assets/` removed |

## Chief of Staff (Clawd HQ) — plugin, enabled in .claude/settings.json

[vedant-shah/clawd-hq](https://github.com/vedant-shah/clawd-hq) is a Claude Code plugin with hooks and a side panel, not a skill folder, so it is not copied here. Install it in Claude Code (v2.1.287+):

```
claude plugin marketplace add vedant-shah/clawd-hq
claude plugin install clawd-hq@clawd-hq
```
