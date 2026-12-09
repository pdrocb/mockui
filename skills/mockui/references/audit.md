# mockui audit

Judge how consistent the product's design is, in the code and on the screen, and return a plan:
the few changes that unify it, in the order to build them. Optional: boards work without it.
Read-only until the owner approves the plan.

Needs the map. With none, run [init.md](init.md) first.

## What it is for

Three to five steps, never a list of everything. Fewer than three is a valid result, and so is
"nothing solid; start iterating".

An audit is not a choice. A compare or flow board asks which one; an audit asks what to do and
in what order, and every step is meant to be built. The owner approves the plan once, drops a
step if they want, and the steps are built in order.

A finding is solid when all of these hold:

- A person looking at the product can see it, or it makes every next change harder.
- It shows up in three or more places.
- Its fix is one clear change, not "rethink the cards".
- There is evidence: the count, the files, the values found.

Not a lint dump, not accessibility, performance or architecture, and never a new visual
language. The audit unifies what the product already is.

## 1. Look

Read the sources in the map, then the screens and components that use them. Look at the
whole product, not the part touched last.

| Look for | Example |
| --- | --- |
| Values written by hand where a token exists | `#1A1A1A` in 14 files, and `colors.text` holds the same value |
| No tokens at all | Every color, size and radius typed where it is used |
| Near-twins in one role | Card corners at 10, 12 and 14; three grays a hair apart for secondary text |
| One job, several components | Two buttons built apart that do the same thing |
| One component, drifting copies | The same header pasted into five screens, each a little different |
| A scale with strays | Type sizes 13, 14, 15, 16, 17 where the scale is 13, 15, 17 |
| States that exist in one place only | Pressed and disabled on one button, missing on its sibling |
| Dead weight | Tokens and components nothing uses |

## 2. Decide what is one token and what is two

Name by role, never by place or by value. The test for every pair of uses: **if one changed
tomorrow, would the other have to change with it?**

- Yes: one token. The white of a card and the white of a sheet are one surface. Do not mint a
  token per place it appears.
- No: two tokens, even with the same value today. The white of a surface and the white of
  text over a photo will part ways in dark mode.

When the project has no tokens, propose the smallest set that covers what is on screen, with
the values it already uses. Never invent a value, and never propose a scale larger than the
product needs.

## 3. Cut, then order

Drop anything that fails the test for solid, merge findings that share one fix, and keep the
five the person using the product gains most from. Then put them in the order to build them:

- A step another one builds on goes first: the token before the components that read it.
- Then what the person using the product gains, then how much cheaper the next change gets.
- Every step leaves the product working and could ship alone, so the plan can stop after any.

Each step carries:

- **Name**, five words, as an action: "One radius for cards".
- **Evidence**: how many places, how many files, the values found, two or three paths.
- **Fix**: the one change, and what it leaves in place.
- **Size**: files it touches.
- **Pixels**: "none change" (pure tokenizing) or "these change" (values get unified), with
  which screens.
- **Needs**: the earlier step it builds on, only when there is one.

## 4. Show it

One board from [board.html](../assets/board.html), built as any board
([SKILL.md](../SKILL.md), Step 5), in the output folder, named for the audit and its date.
Where it differs from a compare board:

- **Frames.** One per step, in order, tagged with its number. At the left what exists today
  (every variant found, side by side at real size, each with its value and count), at the right
  the unified result. No Today frame: each frame holds its own.
- **Card.** The `mk-why` note, two sentences, says that every step gets built and why in this
  order. Then one part per step, in order, with its Changes, tweaks and facts, and with no pick
  button and no `mk-best`: the chrome then shows every step at once, without tabs, and none
  reads as the recommended one.
- **One pick for the plan.** A single `mk-pick` at the end of the card, outside every part, with
  a `data-mk` that names the plan ("Whole plan"). It copies every step's tweaks as they stand,
  each after its number.
- **What comes next.** How the plan runs: one approval, the steps in order, how each is checked.

The words budget of SKILL.md applies: the drawing shows the mess, the text gives the count and
the fix. Verify it as any board (SKILL.md, Step 6).

## 5. Hand off and stop

In chat, as in SKILL.md Step 7: the board open and its name, the plan as one line per step in
order, and what is invented or not verified. Do not fix anything. Close with one question: the
whole plan or the first step only and, when the project needs the owner's word to commit,
whether each step gets its own commit.

## Building the plan

Approved ("go", a pasted plan line), build every step in order with the tweak values the line
carries, or the starred ones. A step the owner drops is left out; "the first only" builds it and
offers the rest in one line.

Each step is its own change, checked before the next starts:

- **No pixel changes**: replace the values with the token, then prove it. Screenshot the
  affected screens before and after; they must match. Say which screens were compared.
- **Pixels change**: apply exactly what its frame shows, and screenshot the result.

Follow the project's conventions and its own verification. Stop and ask only when a step fails
its check or needs something its frame did not show; the steps already built stay. If a step
moved or created a source (a new token file), update the map. At the end, one report: each
step, what changed for the person using the product, and how it was checked.

## Running it again

When the owner asks. Steps that were built are gone; do not list what was dropped unless it grew.
