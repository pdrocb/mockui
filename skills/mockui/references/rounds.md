# mockui rounds

How to build the next round, once the table in [SKILL.md](../SKILL.md) Step 7 says the reply
is one. Everything in SKILL.md still applies: Words, Tweaks and views, The file, and Step 6
before showing the board again.

## 1. Find the board

In the conversation that made it, continue. In a new one, read the map and the board's source
in `.claude/mockui/src/`. If the source is gone, read the built board with its base64
stripped (`sed -E 's/base64,[A-Za-z0-9+\/=]{100,}/base64,…/g'`), never whole.

## 2. Build the round

- **The shape follows the reply.** Run Step 2's compare-or-flow test on what the user just
  said, not on the first request: "what happens when I tap it" turns a compare board's next
  round into a flow.
- **Narrower than the last.** One or two options built from what the user leaned toward,
  never a fresh spread of three unless they ask to start over. The lead says what was taken
  from their feedback, in their terms.
- **Same file.** Edit the source and inline again. The new round takes the place of Options,
  with "Round N" in the kicker. The round before stays on the board, out of sight: its figures
  go, untouched, to the end of the grid, and its parts of the card into one `mk-round` block
  at the end of the card, under one line with what the user said about them. The chrome lists
  each round at the end of the card, and an option chosen there comes back beside the current frames,
  so a letter is never used twice on a board: after A and B come A2 and B2. Today, Pieces and
  What comes next are rewritten for the current round. A round of another shape (a flow
  after a compare) is a new board in its own file.
- **Tweaks accumulate.** A tweak stays for as long as the thing it adjusts is on the board,
  even after the user picked a setting: the pick becomes the pressed and starred setting and
  the others stay available. Remove a tweak only when what it adjusts is gone.
- **The words budget holds.** The lead does not grow with each round's history.
