# mockui init

The first run in a project. Find where the product's design lives, write the map, build the
kit, and draw the gallery so the owner can confirm it was understood. Read-only for product
code.
It sets the skill up; it does not judge the design. That is [audit.md](audit.md).

Steps: 1 Look · 2 Classify · 3 Write the map · 4 Pause: the model for the kit ·
5 Build the kit · 6 Draw the gallery · 7 Verify and hand off · Running it again

## 1. Look

Search the project for, in this order:

- **Tokens:** theme or token files (`tokens.*`, `theme.*`), Tailwind config, CSS custom
  properties in `:root`, styled-system or similar config.
- **Components:** the shared UI directory and the primitives in it (buttons, inputs, sheets,
  cards, navigation, switches).
- **Icons:** the icon library or the icon component that wraps it.
- **Fonts:** font files and where families and weights are declared.
- **Screens:** where screens or pages live, and the navigation shell around them.
- **Real content:** sample or real photos, avatars, seed data, existing copy and locale files.
- **Platform and size:** native app, web, or both; the reference device or viewport; light,
  dark or both.
- **Reference state:** what a typical active account has, from seed data, fixtures, the
  product docs or the empty and full states in the code. If it cannot be told, ask the owner
  once. Boards share it, so two boards of the same screen show the same account.
- **Existing mockups:** a folder that already holds boards or reports. Use it as the output
  folder. If there is none, propose `mockups/`.
- **Design docs and rules:** DESIGN.md, PRODUCT.md, agent instructions, memory. Link them; do not
  restate them.

If two systems coexist (old and new tokens, two component libraries), ask the owner once which
one is authoritative and record the answer.

## 2. Classify

| Level | What exists | What to do |
| --- | --- | --- |
| **System** | Tokens and shared components | Full map |
| **Loose styles** | An interface with styles spread across files, no tokens | Map the real files. Under "Observed", point to where the repeated colors, type and spacing are used. Do not invent token names. |
| **None** | No interface built | Stop. Tell the user this skill proposes on top of an existing interface and to build a base first with a design tool or design skill. |

Tell the user the level in one line.

## 3. Write the map

Write `.claude/mockui.md`. Paths and rules only. No colors, no sizes, no component descriptions:
those are read from the source every time.

```markdown
# mockui map

Level: System | Loose styles
Mapped: YYYY-MM-DD

## Sources
- Tokens: <path(s)>
- Components: <dir>; primitives: <paths>
- Icons: <library and wrapper path>
- Fonts: <paths, where families are declared>
- Screens: <dir>; shell: <path>
- Real content: <paths to photos, seed data, locale files>
- Design docs: <paths>

## Frame
- Platform: <ios | android | web | ...>
- Reference size: <width × height, unit>
- Themes: <light | dark | both>; default: <one>
- Reference state: <the typical active account every board shows, in product terms: what
  they have, who they share with. Described, never copied from a real person's data>

## Output
- Folder: <path>
- File name: <pattern>
- Language of board copy: <language>

## Owner rules
- <standing corrections and preferences the owner has given about mockups, one per line, dated>
```

## 4. Pause: the model for the kit

Steps 1 to 3 were reading. The kit is translation: the product's real components turned into
faithful HTML, once, and every later board inherits the result. So stop here, before building
it, and let the owner choose what builds it.

Tell them in two or three lines:

- What the sweep found: the level, and how far the code is from HTML. A native app (React
  Native, SwiftUI, Compose) is far; a site with CSS variables or Tailwind is close.
- What you recommend and why, from that. Far from HTML: their strongest model at high effort,
  named as it is called today (Opus or Fable, for example), because turning a native header
  or tab bar into faithful HTML is where a smaller model slips. Close to HTML: a mid model is
  enough; say so.

Then ask one multiple-choice question, with the ask-user tool where the harness has one:
"Continue with this model" or "I switched the model". Either answer goes on to step 5. Never
insist and never block: the gallery in step 6 is the check, whatever built the kit.

Skip the question when the session already runs the model you would recommend, or when the
code is close to HTML; say in one line that you are continuing. The effort level is usually
not visible to you, so that line also says this step is best at high effort. If you cannot
tell which model the session runs, ask.

The map is already written, so nothing is lost if the owner leaves to switch: in a new
conversation, init on a project with a map and no kit starts again at this step.

## 5. Build the kit

The pieces every board of this project will share, in `.claude/mockui/`, each built from the
sources just mapped and stamped with `scripts/kit.py` (see "Map and kit" in
[SKILL.md](../SKILL.md)):

| Piece | Build it |
| --- | --- |
| `fonts.css` | `kit.py fonts "Family[:weight[:style]]=path" ...`, one per font file the product loads. It stamps itself |
| `tokens.css` | Base tokens as CSS custom properties, one block per theme, named as in the source. Stamp against the token files |
| `chrome.html` | The reference device's system chrome and the navigation shell (header, tab bar), HTML and CSS, each part with its `data-mk`. Stamp against the shell's components |
| `icons.svg` | One `<symbol id="name">` per icon the gallery and the shell use, paths copied from the icon set. Stamp against the files they came from |
| `photos/` | `kit.py photos <width> "name=path" ...`, six to ten real photos from the product's content; `<width>` is twice the widest a board draws them, in px. It stamps itself. It needs macOS `sips` and `cwebp`; where it cannot run it says how to write them by hand |

The kit is a cache that rebuilds itself, so it can stay out of git; say so to the owner and
leave `.gitignore` to them. Without Python, skip this step: boards then read everything from
source.

## 6. Draw the gallery

One board, from [board.html](../assets/board.html), saved in the output folder and named for
the design system. It is the kit, drawn, plus the core components, so checking it checks what every
board will be built with:

- Color tokens, each with its name, in every theme the product has.
- The type scale, in the real fonts.
- Radii and spacing.
- The core components at real size with their main variants and states.
- The icon set in use, a representative row.
- One real screen frame, system chrome included, to confirm the frame.

Put the date and the commit in the kicker. The gallery is a snapshot for the owner to check, not
a source: build mode never reads it, and it is redrawn by running init again.

## 7. Verify and hand off

Open the gallery, check it against the running product or the code, screenshot it. Each
standing correction the owner gives goes into the map under Owner rules.

The hand-off answers "what do I do now?" in five lines at most:

- The level, in one line, and where the map, the kit and the gallery are.
- "Tell me anything in the gallery that does not match your product."
- Two requests they can type next, written out, about real things seen in this project (a
  screen with a crowded header, a component that exists in three variants). Never generic
  examples.
- When the level is Loose styles, or the same value was seen written by hand in many places:
  one line saying boards already work as it is, and that `/mockui audit` plans the three to
  five changes worth unifying first. An offer, never a condition.

## Running it again

Run again when the user asks, or when build mode finds a path in the map that no longer exists
(then only for that part). Keep Owner rules; replace the rest. Kit pieces are not rebuilt
here unless `kit.py check` calls them stale or missing.
