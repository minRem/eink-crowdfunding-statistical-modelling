# Data and source change record

## 27 November 2026 — repository preparation

- Dataset: **no numerical corrections applied**. Counts, dates, prices, source fields and original row order are unchanged.
- SHA-256 of `data/raw/campaigns.csv`: `64c9a691669bdf0a17532b35ffc73e4761c7857cd44d4399aaab94c9514d31cc`.
- InkJoy: retain 676; tracker alternative 661 is a sensitivity scenario, not an adjudicated correction.
- JITRAINNO: retain 396; previously reported 404/405 and newly retrieved stale snapshots remain unresolved. Do not replace the input with a differently timed observation.
- LINKUADRO and InkJoy: retain original FX quotations despite alternate source quotations; no consistent replacement convention has been established.
- Inkolor: the primary paper's cancellation assertion is qualified as a statement from original screening notes, not newly confirmed evidence. Campaign data are unchanged.
- Main-paper figure caption: remove an unsupported assertion about the exact location/sharpness of quantile crossing; plotted values are unchanged.
- Manuscript: update repository/module paths and describe only the 14 reported simulation settings. Preserve Harvard references and numerical findings.

`docs/input_manifest.json` records the SHA-256 of the supplied analysis dataset. `results/reference/results.json` is explicitly a selection of the supplied numerical record: retain prior/comparison/price results and the 14 simulation settings tabulated in the primary paper, with only its reported inference methods. It is not a fresh fit. `results/reproduced/` records new execution separately. Supplied working files remain outside this repository.

Future corrections should record the original value, replacement, dated evidence, reason, author/reviewer and all affected analyses before rerunning. Do not overwrite the raw dataset silently.

## 28 November 2026 — manuscript consistency edits

- JITRAINNO: the paper's description of the later Kickstarter count now reads 404–405, matching the source register and appendix, instead of a single header value of 405. The analysed input (396) and the 405 sensitivity scenario are unchanged.
- Inkolor: the year (2026) was added to the screening-note cancellation date.
- No numerical results, tables or raw dataset bytes were changed.
