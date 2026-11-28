# Campaign data

`raw/campaigns.csv` is byte-identical to the supplied analysis dataset. No recorded count, price, date, status, currency amount or conversion rate has been corrected. Empty fields mean unavailable/not recorded, not zero. Preserve row order: it indexes pointwise scores and defines the historical first-five sensitivity subset.

| Field | Meaning and caveat |
|---|---|
| `campaign` | Public campaign label; not a creator-group identifier |
| `start`, `end` | Recorded initial campaign dates (ISO format); not comprehensively audited |
| `status` | All eight records are `funded`; the sample excludes unsuccessful and incomplete periods |
| `backers` | Recorded public count proxy; exact close-time timing is not uniform or fully verified |
| `reported_entry_usd` | Provisional entry price in USD; intended one complete frame, excluding shipping |
| `price_source` | Recorded reward page or secondary reporting URL |
| `outcome_source` | Recorded campaign or tracker URL |
| `price_status` | Explicit provenance and verification limitation |
| `original_price`, `original_currency` | Recorded HKD or EUR amount for three converted observations |
| `fx_rate`, `fx_convention` | Recorded rate and direction: HKD per USD is divided; USD per EUR is multiplied |
| `tier_description` | Available user-transcribed reward information; not proof of launch eligibility |

## Selection

The research unit is a completed initial Kickstarter period for a standalone e-paper art or photo frame. Eight completed, funded comparators were identified through public searches. The search is a convenience procedure with unknown ascertainment probabilities, not a prospectively registered census. Failed/unfunded outcomes were sought in the original work but none completing the full period was independently verified. This does not show that none existed.

`provenance/screening.csv` records the eight inclusions and three reported exclusions/leads. Missing URLs for an excluded lead are explicitly left blank. Product differences, nominal duration, creator dependence and changing launch conditions can undermine exchangeability. No creator-group identifiers are recorded.

## Conversion arithmetic

| Campaign | Calculation | Recorded USD |
|---|---|---:|
| Memoir | HKD 1,167 / 7.8334 HKD per USD | 148.977456 |
| InkJoy | HKD 2,172 / 7.7753 HKD per USD | 279.346135 |
| LINKUADRO | EUR 479 × 1.0878 USD per EUR | 521.056200 |

Arithmetic consistency does not validate reward eligibility, timing or the exchange-rate source. Alternate historical FX quotations remain in the source register, without silent substitution. All prices are provisional.

## Integrity and reproducibility

See `provenance/change_record.md` for the no-correction policy, `source_register.md` for inherited evidence, and `retrieval_review.md` for new retrieval observations. `simulation_rng_states.json` contains PCG64 generator states for the 14 simulation settings actually tabulated in the primary paper. It contains no additional campaign observations or unreported simulation outcomes. See `docs/methods.md` for the preservation of the original stochastic streams.

No redistribution licence is asserted for third-party data or linked campaign content.
