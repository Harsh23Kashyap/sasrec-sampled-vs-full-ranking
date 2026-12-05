# Unslop review

Signs list: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (references/signs.md). Screens reviewed as images: qa/screenshots/desktop-home.png, phone-text-250.png and tablet-text-200.png (3 of the 3 allowed), from the second QA run.

## Direction

- Product: shows a recommender researcher how SASRec's lead over popularity changes when the true item is ranked against the whole catalogue instead of 100 sampled items, and lets them check real users.
- Character: exact, printed, unhurried.
- World: a ledger page with a red margin rule.
- Moment: the two rank rulers for one user.
- Signature: the oxblood top-10 cut, drawn at the same place on every ruler.

## Audit by group

- Surfaces and colour: no gradients, glows, blobs or glass. One warm neutral ramp and one accent; the accent appears only on the top-10 cut and the chart margin. No change needed.
- Type: headings at weight 400, labels in sentence case, weights 400 and 500 only, tabular mono figures. Ranks mix integers and halves (2,168.5 next to 1,947); halves are real tie splits, so the format stays and the table caption now says what a half means.
- Icons: none used. No change needed.
- Spacing: 4 px steps; case buttons share one height and gap.
- Copy: no greetings, exclamation marks or hype words; button labels have no trailing periods.
- Components: one chart, two marker styles (filled dot for SASRec, hollow ring for the comparison), no pills or badges.
- Landing and hero: asymmetric split, one text action, no badge above the headline.
- Visuals: the only visual is the research object itself, the rank rulers.
- Motion: no load animation; playback is user-started and hidden under reduced motion.

## Found and fixed

1. Desktop: in the rulers, the comparison model's label ("PopRec 4") sat on top of the row label "Among 100 sampled items". Row labels moved up and the drawing got more height.
2. Desktop: labels for ranks near the catalogue end ran past the right edge ("PopRec" cut off), and the hero ruler was clipped by its minimum width. Labels near either edge now anchor inward, and the minimum drawing width dropped from 560 px to 480 px.
3. Rank table: the half-rank format was unexplained; a caption now says a half counts a tie as half above.

## Enlarged text

- Tablet at 200%: every section reads in one column; headings wrap cleanly; the rulers and chart sit in named scroll regions.
- Phone at 250%: one column, no squeezed text (the QA check passes). The page is long at this size.

## Not re-viewed

The screenshots taken after fixes 1 to 3 were not opened as images, because the review budget was 3 screenshots. The final QA run checked them for overflow, axe violations and squeezed text only.

## Fixed after final verification (2026-12-02)

The final verifier opened 4 screenshots and found 3 defects. Fixed, QA rerun (39 of 39 pass), and desktop-home and step-compare-against-the-transition-control reopened as images (2 of 13):

1. Desktop hero ruler: the axis caption and the 10,000 tick were clipped because the two-column hero is narrower than the 480 px minimum drawing width. Above the 60rem breakpoint the hero drawing now scales to fit; below it the scroll region stays. The full caption and the 10,000 tick now show.
2. The top-10 cut line and band ran through both row labels. They are now drawn as one segment per ruler, starting below that ruler's label.
3. When both settings agree, the case reading now says it once ("Among 100 sampled items and in the full catalogue alike, SASRec ranks it higher.").

Still visible: in the sampled row for user 54 against the transition control, the label "Transition control 2" ends at the cut line.
