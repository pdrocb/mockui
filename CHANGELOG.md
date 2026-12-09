# Changelog

## 1.1.0 · 2026-12-08

- **Audit as a plan.** `audit` returns its findings as steps in the order to build them, not as options to choose from. The board shows every step at once with one **Copy plan** button, you approve once, and the steps are built in order, each checked before the next.
- **Examples on productpedro.com.** The three example boards moved to [productpedro.com/skills/mockui](https://www.productpedro.com/skills/mockui), so installing mockui downloads about 0.6 MB instead of 4.2 MB.

## 1.0.0 · 2026-12-08

First public release.

- **Compare boards.** Today's screen and one to three options side by side, at the product's real size. A card beside the frames gives the recommendation, what each option changes, what it costs, and a button that copies your pick with the values you tuned.
- **Flow boards.** A path drawn step by step, one lane per person or way in. Each step that changes shows its screen with its changes under it; steps that stay the same take one line of text.
- **Tweaks and views.** Buttons that change a size, a label or a density in place, and a "Worst case" view with the longest text, missing photos, and counts of zero, one and four digits.
- **Canvas.** Pan and zoom the whole board up to real size, with the card fixed at the left.
- **Rounds.** Feedback on a board starts a narrower round on the same file; earlier rounds stay one click away.
- **Kit.** Fonts, tokens, icons, chrome and photos built once per project and reused only while their source files are unchanged.
- **Examples.** Three live boards from Mora in English: a comparison, a flow and a short design system page.
- **init and audit.** `init` maps where your design lives; `audit` returns at most five inconsistencies worth unifying.
