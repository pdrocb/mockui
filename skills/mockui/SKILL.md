---
name: mockui
description: "Proposes UI changes as high-fidelity HTML mockup boards for a product that already has an interface. Reads the project's real tokens, components, icons and content and delivers one self-contained board: how it is today, one to three options, the pieces that change, and a marked recommendation. Use when the user invokes /mockui, asks for a mockup, proposal, options or variants of a screen, section, component, flow or UI copy, wants to see a UI change or a plan already decided before it is built, or gives feedback on a board this skill made (that starts the next round). Also sets itself up in a project (init) and audits design consistency, returning a plan of at most five changes that unify it, in the order to build them (audit). If a UI request has several reasonable answers and the user did not invoke it, offer it in one line. Not for creating a design system or a first interface from nothing."
argument-hint: "[init | audit] | [flow | options] <what to propose>"
---

# mockui

Design iteration inside the repository. The product already has an interface; this skill
proposes its next step as a board the owner opens in a browser, compares, and approves before
any product code changes. Product code changes only when the owner names an option as a frame
shows it; anything short of that, ask or redraw, however small the change. It is not a design
foundation: with no interface built yet, say so
and stop (see [references/init.md](references/init.md), level "None").

A board is good when, in this order:

1. **It is faithful.** Every frame is drawn from today's code, tokens, icons and content.
2. **Its options answer the problem** the user stated, and one is recommended, with the reason.
3. **It can be compared.** The same account and content in every frame, and a tweak wherever a
   value is in doubt.
4. **It is read in a minute.** Short text, and nothing changes without being named.

When two rules below pull apart, the one that serves the earlier of these four wins. Speed
never buys back fidelity.

## Modes

| Invocation | What it does |
| --- | --- |
| `/mockui <request>` | Build a board for the request. Runs init first if the project has no map. |
| `/mockui flow <request>`, `/mockui options <request>` | The same, with the shape settled: a path, or looks side by side (Step 2). |
| `/mockui init` | Set up: map where the design lives, build the kit and the gallery. Load [references/init.md](references/init.md). |
| `/mockui audit` | Optional. Judge the design's consistency and return a plan: at most five changes that unify it, in the order to build them, all meant to be built. Load [references/audit.md](references/audit.md). |
| `/mockui` | With no map, run init. With a map, say in three lines what can be asked, with two requests written out about this project's real screens. |
| A reply to a board | No invocation needed. Read it with the table in Step 7 before doing anything. |

The project's own instructions (CLAUDE.md, AGENTS.md, memory, rules) win over this file
wherever they are more specific: output folder, device size, language, the owner's visual rules.

mockui needs no other design skill and works the same without one. When one is in the
session, its output (a direction, a critique, references) is input here: the ideas come from
it; the board, its fidelity and the rule that nothing is built before a pick stay mockui's.

## Map and kit

Two things in the project keep the skill fast without letting it drift from the product.

**The map** (`.claude/mockui.md`) stores where things live: paths and the owner's rules, never
a value. Colors, sizes and shapes are read from the source, so the map cannot go out of date.

**The kit** (`.claude/mockui/`) stores what every board of this project shares, already turned
into board HTML and CSS. Each piece is stamped with the fingerprint of the source files it was
built from, and is used only while those files have not changed.

| Piece | Holds |
| --- | --- |
| `fonts.css` | The product's fonts as `@font-face` rules, embedded and compressed. Written by `kit.py fonts` |
| `tokens.css` | The base tokens as CSS custom properties: color per theme, type, spacing, radii |
| `chrome.html` | The reference device's system chrome and the navigation shell, with their CSS |
| `icons.svg` | One `<symbol>` per icon a board has used. Grows as boards need more |
| `photos/` | Real photos as WebP, twice as wide as the widest a board draws them. Written by `kit.py photos` |
| `screens/<name>.html` | A screen a board drew as context, with its CSS. One piece each (`screen-<name>`), added by the board that first needs it |

The script is `scripts/kit.py` in this skill's folder; run it from the project root.
`kit.py check` lists every piece as fresh, stale or missing:

- **Fresh:** use it as it is. Do not read its sources again.
- **Stale or missing:** build that piece from its sources, save it, and record it with
  `kit.py stamp <piece> <file> <source>...` (`--add` when adding icons to a piece). `kit.py fonts`
  and `kit.py photos` build and stamp in one step.
  A project with no kit gets its pieces this way, the first time a board needs each.

The kit covers what surrounds the subject. Whatever the request is about is read from the
source every time, kit or not. A screen read from source only to stand around the subject is
saved as a `screens/` piece and stamped against its components, so the next board that needs
it as context takes it from the kit. Never reuse CSS from an older board: the kit is the only
reuse because it is the only one that is checked. Without Python, skip the kit and read
everything from source.

## Step 1: Load the map and check the kit

In one batch: read `.claude/mockui.md`, read [assets/board.html](assets/board.html), and run
`kit.py check`. With no map, run init first. A path in the map that no longer resolves means
that part of the product moved: run init again for that part only and tell the user in one line.

## Step 2: Read the request

Decide five things from what the user said. Do not interview; ask only when two readings
would produce different boards (which screen, which element), with one multiple-choice question.

**Scope.** Draw what the request is about and only enough around it to judge it.

| The request is about | Draw |
| --- | --- |
| A screen, navigation, hierarchy | The full screen at real size, system chrome included |
| A section of a page | That section with the neighbors above and below |
| A component (navbar, card, sheet, button) | The component in place, with a slice of real context behind it |
| An atom (icon, color, label, copy) | The atom at real size where it lives, plus enlarged |

**Compare or flow.** Ask what is being decided: can it be judged on one screen, at one
instant? One option or three, the test is the same.

- **Yes:** compare, the rest of this file. What changes is how one thing looks.
- **No, judging it takes what came before or what comes after:** a flow. What changes is the
  path a person takes. Two people, an entry from outside the app (a notification, a link), or
  a problem like "I never get there" or "after I do X" nearly always mean flow. Load
  [references/flow.md](references/flow.md): it replaces Today and Options in Step 5.

The request settles it when it says so ("the flow", "options for"). When neither reading is
clear, ask which, with "the whole path" among the choices. A flow
where one step has several possible looks gets a flow board first, and that step a compare
board after the path is picked.

**How many options.**

| The user | Options |
| --- | --- |
| Brought a plan or a decision already made | 1: what was decided, drawn as written. An open question a frame can show both ways is a tweak; the rest go in What comes next. Nothing it settled comes back as an option |
| Did not ask for variants | 1, solid |
| Asked for variants, options, alternatives | 2, genuinely different |
| Asked for more, several, many | 3 |

Never more than 3: past three, options get skimmed instead of compared. With two or more,
exactly one is recommended.

**Whether a board is needed.** A change with one obvious answer (a color, a spacing value, a
typo) needs no options. If the skill was invoked, show before and after in one board; if not,
just make the change.

**Static or live.** Static is the default: anything judged standing still, which covers
layout, hierarchy, copy, color and every mobile screen. Go live only when what is being
decided is behavior (scroll, hover, press, a transition): still one HTML file, using the
template's live block, with real scroll, working interactions and a switcher between options.

A terse request gets a terse board. A detailed brief gets every point of it addressed.

## Step 3: Read the real thing

Open the source of everything the board draws that the kit does not already hold fresh:

- The component for each element drawn: structure, sizes, states, and the conditions that
  show or hide its parts.
- The tokens those components use.
- The icons. Copy the real SVG paths; a hand-drawn icon is a different icon, and the owner
  ends up judging the drawing.
- Real content: the product's copy, photos and data shapes. No lorem ipsum, no gray boxes
  standing in for photos: placeholders hide what real content breaks.

Read in batches. List the files first, then read them together in parallel calls; a second
batch covers what the first reveals. It is the same reading in a fraction of the round trips.
Skip no file to save time.

**One state, all the way through.** A frame shows one account at one moment: the reference
state in the map, or the typical active account when the map has none, never the emptiest.
Every component in the frame obeys it, the ones that are only context included. Name the
state under the lead. Other accounts, empty or full, are views.

Before proposing a new element (badge, chip, icon, control), search the code for one that
already exists and use it.

## Step 4: Choose the options

Write the problem in one line, in the user's words, with its number when it has one (height
before the first item, taps, lines of text). Then name each option and the axis it moves:
layout, hierarchy, density, interaction, placement, wording, motion.

- Every option reduces the problem. Give the number for Today and for each option.
- Options differ in kind. Two that differ only in a color or a label are one option.
- Every option could ship tomorrow. No strawman to flatter the favorite.
- No option undoes a decision the owner already recorded in the product docs, unless the
  request reopens it.
- Fewer good options beat the count asked for. If only two answer the problem, give two and
  say so in the why note.

Pick the recommendation from the product and the person using it (what the app is for, who
uses it, how often, what the docs say), not from taste alone.

## Step 5: Build the board

Fill a copy of [assets/board.html](assets/board.html). Its chrome (classes prefixed `mk-`) is
fixed: same order, labels and styles in every project, so the eye tells the board from the
product. The chrome's styles and script are not in the template: `kit.py inline` puts them in
when it builds the board, so there is nothing to copy, read or restyle. The product appears
only inside the frames; its CSS goes in the product `<style>` block.

Sections, always in this order, so the owner learns once where to look. Drop one only when it
has nothing to say. A flow board swaps Today and Options for its flows
([references/flow.md](references/flow.md)).

1. **Header.** Kicker (`Project · Area · theme, device · date`), title, a one-sentence lead
   that says what is being decided, and the state the frames show.
2. **Today.** How it is now, as the first frame of the grid, so every option sits beside
   what it replaces. Skip it for something that does not exist yet.
3. **Options.** Same content and scroll position in each, so the only difference is the thing
   in question. Each carries a letter, a name, its Changes list and three facts: when it wins,
   what it costs, and whether it uses what exists or needs something new. All of it is read
   in the card beside the frames, one option at a time when there are two or three. The card
   opens on the recommended one, with the reason in the `mk-why` note at its top.
4. **Pieces.** The components and atoms that change, pulled out: at real size, and enlarged
   ×3 when small. This is where details get judged.
5. **What comes next.** What implementing the pick would touch, in product terms.

### Words

The frames do the talking. Most people look at the pictures and read little, so write what a
picture cannot show: a reason, a cost, something invented. Aim for the middle: enough that
the owner follows what changed without asking, and no more. A board that leaves the owner
lost is as wrong as one they will not read.

| Where | At most |
| --- | --- |
| Lead | 1 sentence, 25 words |
| Why (`mk-why`) | 2 sentences: the pick and its reason; the second choice and when it wins |
| Option name | 5 words |
| Changes list | 2 to 4 lines, 10 words each |
| Each fact | 10 words, a fragment |
| Note under a heading or on a piece | 1 line, or none |
| What comes next | 4 bullets, 12 words each |

- Start with the point, in the user's own words for things. Active voice, second person.
- Name the thing and its number ("the photo goes from 68 to 96"), never "improves hierarchy":
  a number can be checked against the frame.
- No hedges, no "not X but Y", no closing line that sums up, no em dashes.
- Say each thing once. What the lead said, the why and the captions do not repeat.

**Nothing changes unannounced.** Compare each option's frame with Today, element by element.
Everything that moved, appeared, disappeared, changed size or changed what it opens goes in
that option's Changes list (`mk-changes`), small related changes grouped on one line. A
change every option shares goes first in each list, marked as shared ("In all three: …"). The
owner reads the caption of the option in front of them, not the lead or the chat, and a
change they have to spot alone reads as a mistake.

### Tweaks and views

Each is a selector that sets a CSS variable the product CSS reads with `var()`. A tweak sits
with its option's text and sets that option. Views sit once, in the header, and set every
frame.

- **Tweaks** are values someone has to choose: a size, a density, icon alone or with text.
  Two to four settings from the token scale, named in one or two words. One carries the star
  (`data-rec`): the one you recommend, or the one the user already agreed to.
- **Views** show the same design with other content: a long name, no photo, an empty
  account. Nothing to choose, so never a star.
- **Per element, not per option.** List the values in doubt first; each tweak then goes on
  every option that draws the thing it adjusts, and only there. Options may end with
  different tweaks. Tweaks on the recommended option alone tell the owner the others cannot
  be tuned, which is false.
- **A tweak is not an option.** An option changes what the thing is; a tweak, how much.
- Declare each variable's default on `.mk-opt` (`.mk-flow` in a flow board), where the buttons
  write it. Declared on the frame or below, the default wins and the buttons do nothing.

**Worst case.** When the frames hold content that varies, add one view named "Worst case"
without being asked, built from what the frame draws:

| The frame shows | Worst case |
| --- | --- |
| Text | The longest the product allows (`maxLength`, a column size, a line clamp). With no limit, the longest real one in the copy or seed data, doubled |
| Text the product translates | The locale where that string runs longest |
| Something optional (photo, note, avatar) | Missing |
| A count | Zero, exactly one (the plural), and one with four digits |
| A photo or video | The other orientation |

One view for all of it. An option that breaks there is fixed before the board is shown; if it
cannot be, its cost fact says what breaks.

Two more cases, each only when it applies:

- **Failed or loading.** When what an option changes can fail or load, a view shows that
  state, with the product's own copy for it. If the product has none, draw it and name it as
  invented in the hand-off.
- **The other theme.** When an option changes a color or a surface and the map lists both
  themes, Pieces shows the changed piece in each. A piece, not a view: color is judged up close.

### The pick button

Every option, never Today, ends with the template's `mk-pick` button. It copies one line: the
board's title, the option's `data-mk`, and each tweak as it stands (views are left out). The
owner pastes it in the chat, so a pick arrives with the values they left set.

### The file

- **Source, then board.** Write the filled template to `.claude/mockui/src/<file name>`,
  pointing at files instead of pasting them, with paths from the project root:
  `/*embed:<path>*/` puts a CSS file inside a `<style>`, `<!--embed:<path>-->` puts HTML or SVG
  in the page, and `url(embed:<path>)` or `src="embed:<path>"` embeds an image. The template's
  two `@mockui/` lines bring in the chrome the same way; leave them as they are. Then
  `kit.py inline <source> <board>` writes the board: one self-contained HTML file with no
  network requests, and prints its size with a note when something can be lighter. To change
  a board, edit its source and inline again; never read a built board whole, it is megabytes
  of base64.
- **Real size.** 1 CSS px is 1 pt or px of the product. The chrome scales whole frames to fit
  the options side by side. Its bar, fixed at the bottom, opens a canvas: the card stays at the
  left and the rest of the board goes on a surface that pans and zooms up to real size; a click
  on a frame chooses it in the card and brings it close.
  Never redraw smaller: a redrawn frame loses the product's proportions, a scaled one keeps them.
- **Labels.** Every frame, option and piece gets a `data-mk` name ("B · Header"), so feedback
  can point at it.
- **Language.** Write the board in the language the user is speaking, following the project's
  copy rules. The template's labels are in English: translate all of them, their help text
  and the `lang` attribute, so no board mixes two languages.
- **Name and folder** come from the map. Default name: `Topic, short description.html`.

## Step 6: Verify before showing

Open the board in a browser, take a screenshot and look at it (with no browser tool, or one
that refuses a local file this size, headless Chrome `--screenshot` works). Check each line,
and fix what fails before telling the user:

- The console is clean and every font and image loaded. Product styles all failing at once
  usually means one malformed value broke the stylesheet.
- Every option renders, and nothing overflows or is cut off, in "Worst case" too.
- In the screenshot, each option can be told from the others and from Today without reading
  its name. Two that cannot are one option: cut one and say so in the why note.
- Every tweak and view changes what it says, at every setting, and each tweak sits on every
  option that draws its element.
- Each pick button copies its option's name and the tweaks as they stand, and the canvas
  opens beside the card, brings a clicked frame close and closes back to the page.
- Every frame shows the state named under the lead, context components included.
- Every difference between an option and Today is in its Changes list.
- The text is inside the budget and says nothing twice.
- In a live board, every option was flipped to and every interaction used.

Compare against the running product when there is one.

## Step 7: Hand off and stop

The message in chat has three parts, in this order, and the Words rules apply to it:

1. The board, already open in the user's default browser (`open` on macOS, `xdg-open` on
   Linux, `start` on Windows), and its name. Nothing to click: a file card, a link to the
   file or a command for the user to run opens it in the host's own viewer, or not at all,
   and those viewers cannot show a board. To see it again, the user asks and you open it.
2. The recommendation, in one line.
3. What is invented, not faithful or not verified, one line each.

The options are on the board; the message does not describe them. Do not change product code:
the board exists so the decision comes first.

Close by asking which one to build. Then read the reply before doing anything:

| The reply | Do |
| --- | --- |
| Names an option and nothing else ("B", "go with B", a pasted pick line) | Build it with the tweak values the pick carries, following the project's conventions and its verification. Then "After the pick" |
| Names an option and changes it ("A, but full width") | Ask once, multiple choice: build it with that change, or redraw it first? Say which you would do. No frame shows the change, so the call is theirs |
| Reacts, prefers, asks "what if", wants more | A new round. Load [references/rounds.md](references/rounds.md) |
| Doubts one value, not the direction ("maybe icon only is unclear") | A tweak on that option, so they can see both |
| Corrects fidelity ("that button has no border anymore") | Fix the board in place. A standing rule also goes in the map under Owner rules |

A message that mixes a reply to the board with something else (a question, a change to this
skill) is two requests: answer each.

### After the pick

**Check what was built against the frame.** Screenshot the running product on that screen and
set it beside the chosen frame. Go through the option's Changes list, then the frame element
by element, and call each one matched, adapted (say why), missing or added. Fix what is
missing or added before calling it done. The account on screen is rarely the reference state,
so compare structure, sizes and spacing, not content. With nothing to run the product on, say
the check was not made.

**Keep what the rounds taught.** Look back over the board's rounds for taste the owner showed
that no rule records: a correction that was not about fidelity, an option turned down with a
reason, a tweak moved off the star. Propose at most two rules in chat and write only the ones
they approve, where the project keeps its design rules: the design doc in the map. The map's
Owner rules are for how boards are drawn; they hold these too only when the project has no
design doc, and mockui never creates one. Each rule names a class of thing ("cards", not
"this card"), uses the product's own token or value, carries the owner's words and the date,
and comes with one line on what it is for: the next screen it would settle without a board.
Never supply a reason they did not give: ask. Most boards teach nothing new; then say
nothing.

**Leave the board out of the record.** Update the project's design docs (its design system,
its product doc) to what was built, in words that stand without the board. A board is for
deciding: it is disposable, and never cited as the source of a decision.

## When the skill was not invoked

If a UI request has more than one reasonable answer, offer once, in one line: "Want me to
propose this on a board first?" If the user says no, or the change is simple, do the work
directly. Never run the full flow uninvited: a board costs minutes the user did not ask to
spend.
