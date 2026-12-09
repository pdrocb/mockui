# mockui audit

Judge how consistent the product's design is, in the code and on the screen, and return the
few things worth unifying before iterating. Optional: boards work without it. Read-only until
the owner picks a finding to fix.

Needs the map. With none, run [init.md](init.md) first.

## What it is for

Three to five findings, largest first. Never a list of everything. Fewer than three is a
valid result, and so is "nothing solid; start iterating".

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

## 3. Rank and cut

Order by what the person using the product gains, then by how much cheaper the next change
gets. Keep the top five at most. Drop anything that fails the test for solid, and merge
findings that share one fix.

Each finding carries:

- **Name**, five words, as an action: "One radius for cards".
- **Evidence**: how many places, how many files, the values found, two or three paths.
- **Fix**: the one change, and what it leaves in place.
- **Size**: files it touches.
- **Pixels**: "none change" (pure tokenizing) or "these change" (values get unified), with
  which screens.

## 4. Show it

One board from [board.html](../assets/board.html), built as any board
([SKILL.md](../SKILL.md), Step 5), in the output folder, named for the audit and its date.
One section per finding, in rank order: at the left what exists today (every variant found, drawn side by side at real size, each with its value and count), at the right the
unified result. The first finding carries the "Recommended" tag. The words budget of
[SKILL.md](../SKILL.md) applies: the drawing shows the mess, the text gives the count and the fix.

Verify it as any board (SKILL.md, step 6).

## 5. Hand off and stop

In chat: the path, then the findings as one line each, largest first, and which one to start
with. Do not fix anything.

## Fixing a finding

Only when the owner picks one, and one finding per change.

- **No pixel changes**: replace the values with the token, then prove it. Screenshot the
  affected screens before and after; they must match. Say which screens were compared.
- **Pixels change**: the owner already saw before and after on the audit board. Apply exactly
  that, and screenshot the result.

Follow the project's conventions and its own verification. If the fix moved or created a
source (a new token file), update the map. Then offer the next finding in one line.

## Running it again

When the owner asks. Findings that were fixed are gone; do not list what was already declined
unless it grew.
