# mockui flow boards

How to build a board when Step 2 in [SKILL.md](../SKILL.md) says the decision is a path, not a
look. Everything in SKILL.md still applies (fidelity, one state, Words, Tweaks and views, The
file, Step 6, Step 7); this file only replaces Today and Options. Header, Pieces and What
comes next stay as they are, with "Flow" in the kicker.

## What changes

| Compare | Flow |
| --- | --- |
| An option is a frame and its part of the card | An option is a whole path, a `mk-flow`, and its part of the card |
| Today, A, B, C side by side | Today's path first when it is the problem, then each flow beside it: a column each, read downward. One flow alone lies down, its lanes left to right |
| One number per option | One number per person and per way in, in `mk-count`, a `<span>` each |
| Changes list per option | A Changes list under each step that changes, and each "what if" at the end of its lane |
| Up to 3 options | Up to 2 flows, plus Today: a third full path is not compared, it is skimmed |

## Build each flow

Use the template's flow block in place of the grid. Words about a step sit beside it, so the
owner sees the screen and reads next to it, in the canvas too. The card holds only the decision:
the `mk-why` note, and one part per flow with its tweaks, facts and pick. A part has no header and
no lanes: the flow's header and its lanes already say them, and its tab takes the flow's tag.
Views go in the header.

1. **Lanes.** One lane per person the path involves, or per way in when one person has
   several with their own screens. Each is named by who they are and what they are doing.
2. **Steps, in order.** Start where the person starts and end where they arrive or get
   lost. Between two steps goes an arrow that says what is tapped or what happens.
3. **Draw only what changes.** A step whose screen differs from today is a frame at half
   size, numbered, with its Changes list under it. A step that stays as it is today is a `mk-node`: one line of words and "Same as
   today". A system surface (a notification, a share sheet) is a piece in a `mk-step
   mk-shot`. Half size is for reading the path: the canvas shows every step at real size,
   and what gets judged up close goes in Pieces.
4. **Today's path, when it is the problem.** It goes first and shows where it breaks: the
   step where the person gets lost is a `mk-node mk-dead`. A path the user already decided (a
   plan) has no Today block: what each step replaces is in its Changes list, and today's
   number sits beside the flow's. If every lane of Today arrives, and the user brought no
   plan and did not ask for a flow, the problem is not a flow: go back to compare.
5. **Branches.** Every "what if" the path raises (another way in that joins the same steps,
   two at once, they do not tap, it fails) goes in a `mk-branch` line at the end of its lane,
   in each flow, with where it leads. A branch that changes a screen
   becomes a view on that step.
6. **The number.** Taps and screens to arrive, per person and per way in, for Today and for
   each flow. "Does not get there" is a number.
7. **Same steps, same order, in every flow.** The chrome keeps each step at the same height
   across the columns, so the eye finds the difference by position. The recommended flow's
   part of the card carries `mk-best`; each part, never Today's, ends with its facts and one
   pick button.

## Verify, on top of Step 6

- Each lane reads without the chat: a start, a tap on every arrow, an end.
- Every frame differs from today, and every difference is in the list under it.
- Every flow answers every branch Today has.
- Today's path was read from the code (navigation, what a notification opens, where a close
  returns to), not assumed.
