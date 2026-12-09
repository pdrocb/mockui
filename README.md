# mockui

mockui is a skill for Claude Code and Codex for exploring a UI change before anyone builds it. It draws one to three mockups of a screen, component or flow next to what you have today, from your app's own design system and content, and recommends one. Mix the ones you like and go another round until you have the one to build. Your code stays untouched until you pick.

![A mockui board: Mora's Your people screen today, next to two options, with a decision card on the left](docs/images/compare-options.webp)

<sub>The Your people screen of [Mora](https://apps.apple.com/app/mora-family-journal-and-album/id6826450291): today, A and B. [Open this board](https://www.productpedro.com/skills/mockui/examples/compare-options.html).</sub>

## Install

Claude Code:

```text
/plugin marketplace add pdrocb/mockui
/plugin install mockui@productpedro
```

Claude Code, Codex and other agents:

```bash
npx skills add pdrocb/mockui
```

Use one method per agent: in Claude Code, both installs give you two copies of the skill. Start a new session after installing.

## It starts with your design system

On the first run, mockui reads your code for tokens, components, icons, fonts and real content. Then it:

1. Tells you what it found: a design system, loose styles, or no UI. With no UI, it stops.
2. Writes a map to `.claude/mockui.md` with file locations and your rules, never values.
3. Builds an HTML kit of your components in `.claude/mockui/`. A piece rebuilds when its source changes.
4. Renders the system on one page for you to check. Each correction you make becomes a rule.

![The short version of Mora's design system: one screen beside its type, colors, radius, spacing, components and icons](docs/images/design-system.webp)

<sub>Mora's design system, short version. [Open it](https://www.productpedro.com/skills/mockui/examples/design-system.html).</sub>

## Use

| You type | You get |
| --- | --- |
| `/mockui the profile header feels crowded` | What you have today, plus one to three options |
| `/mockui variants of the empty state card` | Variants of one component |
| `/mockui how does someone invite a friend from a notification?` | The flow, step by step |
| `/mockui audit` | A plan of up to five fixes for inconsistencies, in the order to build them |
| `/mockui init` | The design system setup, again |

Plain requests work too: "show me options for the profile header". Installed as a plugin, the command is `/mockui:mockui`. Boards use the language you write in.

The board opens in your browser. Press **Copy pick** on the option you want and paste it in the chat; mockui builds it with the values you set, then checks the running app against the frame. To keep exploring, reply with what to keep, change or mix ("A's header with B's buttons"), and it draws a new round on the same board. Earlier rounds stay one click away.

## Which model to use

In Claude Code, this is what I use:

| You want | Model · effort |
| --- | --- |
| Options that move far from what you have today, to mix across rounds | Opus · xhigh |
| To see a change you already defined | Opus · medium |
| A new flow from a rough idea and some context | Fable · medium |

xhigh gives the most varied options, but it takes much longer and uses more of your plan. Try lighter combinations first; for many changes they're enough.

## What a board shows

- **Today first**, then each option at real size with the same content.
- **A recommendation**: the reason, what each option changes and costs, and which existing components it reuses.
- **Tweaks** to try a size, label or density in place.
- **Worst case**: the longest text your app allows, missing photos, zero and four-digit counts, the longest locale.
- **Canvas** to zoom and pan the whole board.

## Flows

For questions about a path ("people never find this screen"), mockui draws each step in order. A step that changes shows its screen with the changes under it. A step that stays the same is one line.

![A flow board: the steps of creating a moment in Mora, each screen with its changes listed under it](docs/images/flow.webp)

<sub>Creating a moment in Mora. [Open this board](https://www.productpedro.com/skills/mockui/examples/flow.html).</sub>

## Who it's for

Product designers, product managers and frontend developers working on an app with a solid design base. Bring a rough idea to get options, or a defined change to see it before anyone builds it. A loose system works with less polish; start with `/mockui audit`.

## Why I built it

I used to design changes to Mora in a design tool and hand them to Claude Code as Markdown and screenshots. It was slow, and the designs went stale as the app changed. Designing inside Claude Code was faster, but a plan doesn't show a screen, and the mockups I asked for came out different every time. I turned what worked into a skill.

## mockui, a design tool or a plain prompt

| | mockui | Design tool | "Make me a mockup" |
| --- | --- | --- | --- |
| Your real tokens, components and content | Yes | If the library is up to date | Made-up styles |
| What you have today next to each option | Always | If you paste it in | Rarely |
| New rounds that mix options | Yes | By hand | Starts over |
| A recommendation with reasons | Yes | Depends on the designer | Sometimes |
| Worst-case content | Built in | By hand | No |
| Code untouched until you pick | Yes | Yes | Often edits right away |

## FAQ

**Does it change my code?**
Only after you pick. Until then it writes only to `.claude/`.

**Does it replace Figma?**
No. Use Figma for blank-canvas exploration and your team's library. Use mockui to decide the next change to an app that exists.

**Is the mockup the final design?**
It's a starting point. Compare options, mix them over a few rounds, and mockui builds the one you pick with your real components.

**Does it work on a new app?**
No. It needs screens to start from.

**Web or mobile?**
Both, at your app's real size.

**Can I share a board?**
Yes. A board is one self-contained HTML file and opens in any browser, offline too.

**Does anything leave my machine?**
mockui adds no service. Its scripts run locally and boards load nothing remote.

## For developers

- **Kit.** Each piece in `.claude/mockui/` stores a fingerprint of its source files. `kit.py check` lists stale pieces; `kit.py inline` packs fonts, photos and icons into one file per board.
- **Requirements.** Python 3 (standard library) for the kit. Chrome, so the agent can screenshot and check a board before showing it. `cwebp` (`brew install webp`) to compress photos. Without Python, mockui reads everything from source on each run.
- **Manual install.** Copy `skills/mockui` into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex).

```text
skills/mockui/
├── SKILL.md          the workflow the agent follows
├── references/       flows, rounds, init and audit
├── assets/           board template, CSS and script
└── scripts/          kit.py and its tests
.claude-plugin/       plugin and marketplace manifests
```

## About

The examples come from [Mora](https://apps.apple.com/app/mora-family-journal-and-album/id6826450291), an app where parents keep their kids' story, and the app mockui grew up on. More on [the mockui page](https://www.productpedro.com/skills/mockui). Changes are in [CHANGELOG.md](CHANGELOG.md). MIT License.

Made by Pedro Conchas · [pedro@productpedro.com](mailto:pedro@productpedro.com)
