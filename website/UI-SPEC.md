# UI spec: sampled versus full-catalogue ranking for SASRec

## Audience and job

A recommender-systems researcher who knows SASRec and the 100-negative protocol, reading for five minutes. The job: see what the paper measured, how close our rerun of its protocol came, what changes when the true item is ranked against the whole catalogue, and check one real user's ranks for themselves.

## Research object

The thing being measured is a rank: how many items a model scores above the item the user actually chose next. The paper counts that rank among 100 sampled items; our study counts it again among every item in the Amazon Games catalogue. Both end in the same top-10 cut. The site is built around that one object.

## Type pairing

- Headings: Baskerville (system on macOS), falling back to Georgia. It reads like a printed ledger, which suits a page about counts and positions.
- Text, labels and controls: Gill Sans, falling back to the system sans.
- Ranks and figures: Menlo with tabular figures, so columns of ranks align.
- Sizes: 15, 17, 20, 26, 36 px steps; weights 400 and 500 only.

## Palette and contrast

Paper neutrals tinted warm, one oxblood accent taken from a ledger's red margin rule. The accent marks the top-10 cut on every ruler and the pre-registered margin on the chart, and nothing else.

| Role | Light | Dark |
|---|---|---|
| Page | #fbfaf7 | #16140f |
| Raised surface | #f2efe8 | #211e18 |
| Text | #1d1b18 | #ece8df |
| Muted text | #5c574f | #a9a293 |
| Accent (cut rule, margin) | #660011 | #e7a3ab |

Every text and line pair is declared in palette.json and checked by `prt contrast` (text 4.5:1, lines and large text 3:1).

## Spacing

4 px grid. Page edges 24 to 32, panels 20, gaps inside a group 8 to 12, between groups 32 to 48. One row height for the case list.

## Layout archetype

Two-column first screen: question, the paper's result and our finding on the left; one saved case drawn as two rank rulers on the right. Below it the case bench (case list, comparison choice, rulers, rank table, export) as the one application view, then the one measured chart, then labelled disclosures. Single column under 60rem.

## Signature visualisation

Two rank rulers on one log axis for one real user: the sampled ruler is a short stub that ends after 100 items, the full ruler runs to the end of the catalogue. The top-10 cut sits at the same place on both. SASRec is a filled ink dot, the comparison model a hollow ring. The point the picture makes: a rank that clears the cut among 100 items can sit thousands of places deep in the catalogue.

## The one chart

Relative NDCG@10 gain of SASRec over PopRec, full ranking and 100 sampled items, each with its 95% interval, and the difference D with its interval against the 0.20 margin line. Values come from claims C1 and C2 through data.json.

## Control states

Case buttons and comparison radios: rest, hover (surface step), focus (3 px ring in text colour), selected (ink fill, page-colour text, aria-pressed or checked). Export and Play: one primary style. Loading: status line with aria-busy. Error: one sentence plus Retry.

## Motion

One optional playback: Play steps through the saved cases once, 1.6 s each, and stops at the last. It is user-started, pausable, pauses when the tab is hidden, and the Play button is hidden under reduced motion, where the bench is fully usable by selection. No load animations.

## Copy tone

Plain declarative sentences with denominators. Each claim sits under a heading that names its own setting: paper protocol, full ranking, or the transition control. No exclamation marks, no hype words.

## Numbers

Every number in the prose is a display value of a claim in claims.json, and the headline values are rendered from data.json. Per-case ranks come from results/primary/per_user.jsonl, which the independent validator passed; build/check_projection.py compares every projected row back to it. Axis tick labels (powers of ten) are structural.

## References used

1. The paper's Table III layout: datasets as row groups, models as columns. Informed the rank table on the bench, models as rows, protocols as columns.
2. Krichene and Rendle, "On Sampled Metrics for Item Recommendation" (KDD 2020), the closest prior work: its argument that sampled metrics can disagree with full ones informed showing both rankings for every case side by side, on one shared log axis.
3. Ledger and register paper with a red margin rule. Informed the warm paper neutrals and the single oxblood accent for the cut.
4. Unslop signs list (Damir Sokolovsky, CC BY 4.0): informed the quiet chrome, sentence-case labels, no glows or pills, one accent.
5. Interval plots in clinical trial reports (estimate, interval, margin line). Informed the chart: one row per quantity, margin as a vertical rule.
