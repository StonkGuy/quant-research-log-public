# The measured maker share was measuring the wrong thing

Written 2026-08-07, working the `RESEARCH_QUEUE` item "maker share is the biggest
recoverable lever". The lever is real but smaller than the queue entry claims, and getting
to the number turned up two bugs in the measurement itself and one in live routing.

## The number

Corrected, notional-weighted, over every market order the canary routed between
2026-08-06T08:17 and 2026-08-07T00:19 (`research/fill_telemetry_report.py`):

| stage | rows | notional $ | share |
| --- | --- | --- | --- |
| `maker_residue` (maker missed, taker paid) | 2 | 2,769 | 40.1% |
| `maker_filled` | 2 | 2,127 | 30.8% |
| `timeout_fallback` (partial maker) | 2 | 2,007 | 29.1% |
| `maker_exception` | 1 | 0 | 0.0% |

**Maker share is 59.9%, not the 33% recorded in the queue.** Slippage on the two rows that
carry a fill price is −9.77 bp notional-weighted — favourable, as passive fills should be.

That re-prices the lever. From `canary_exec_leak`: 33% → 0.676, 60% → 0.761, 85% → 0.840.
Starting from 60%, the remaining headroom to 85% is **+0.079 Sharpe**, not +0.16. Still
positive, still execution-only, but no longer the largest item on the board.

**Sample is 7 fills over 16 hours.** Every statement above is a mechanism claim or an
arithmetic one. Nothing here is a statistical claim and none of it should be tuned on.

## Bug 1 — stop placements were counted as taker fills

12 of the first 19 telemetry rows had client ids ending `:sl`. Those are protective-stop
trigger orders. They fill nothing. `_submit_request_with_retries` called `record_fill` for
every successful submission regardless of order type, so each placement was written as a
completed taker fill at `fill_ratio` 1.0 with a notional. That is how a 60% maker share
reads as 33%: the denominator was mostly orders that never traded.

Fixed by recording only `order_type == "market"`. The `return` for non-market orders is
inside the same `if`, so the guard is nested rather than folded into the condition —
narrowing the condition would have dropped the return and re-submitted duplicate stops.

## Bug 2 — no taker fill price was ever captured

Every taker row had `"fill_price": null` and a `fill_ratio` of exactly 1.0. Both were
fabricated. The recording site read `raw.get("filled_quantity")` and
`raw.get("average_fill_price")` off the create-order response, but the adapter only renames
CCXT's `filled`/`average` to those names inside `fetch_order_status`. On the submit path the
keys never existed, so quantity silently fell back to *requested* and price to `None` —
which also means `slippage_bp` was never computed for a single taker fill.

Hyperliquid compounds it: it answers with the numbers nested under
`info.response.data.statuses[].filled` as `totalSz`/`avgPx`, and CCXT leaves the top level
empty in that shape. `HyperliquidAdapter.fill_from_create_response` now reads the CCXT keys
first and falls back to the venue payload. It never raises — it runs after an order has
landed, and a parse fault must not look like a submission failure and retry a live order.

Consequence worth stating plainly: **the taker side of execution cost has been unmeasured
this whole time**, on a book where taker-vs-maker is the difference between Sharpe 0.68 and
0.84. The maker side was measured because it reads `fetch_order_status`, which normalises.

## Bug 3 — min-notional orders could never fill maker

The AVAX entry on 2026-08-07T00:16 failed with `Order must have minimum value of $10` on a
$10.00 order. Not a fluke, and not a venue quirk — it is deterministic:

`_size_request` bumps any sub-minimum order to exactly `$10 / entry_price`, priced at the
**decision** price. `attempt_maker_first` then posts at the **touch** — the best bid for a
buy, which is below the decision price. Same quantity, lower price, notional under $10,
rejected. Every buy that gets the min-notional bump has its maker leg rejected, always.

The guard now skips the maker attempt when `quantity × post_price` is under the venue
minimum and routes straight to taker, which is where those orders ended up anyway, minus a
guaranteed rejection and a telemetry row mislabelled `maker_exception`. Sells are unaffected
— the ask is above the decision price — and the test asserts that asymmetry.

Sizing was not touched. Bumping quantity to clear the minimum at the *post* price would
change position size to serve execution, which is the wrong direction of causality.

## What actually caps the maker share

Of the 40.1% that paid taker, essentially all of it is one BTC entry: posted at the touch,
dwelled the full 180s (the configured maker wait on the VPS), filled
**0.0**, then crossed for the full size. The DOGE sell in the same window filled 97.2% passively.

So the cap is not a routing decision, as first suspected from the polluted `taker_only`
count — it is the resting order being left behind when price walks away. Two candidate
fixes, both routing changes, both requiring evidence this sample cannot supply:

1. **Longer dwell.** 180s is 1.25% of a 4h bar on a strategy where seconds are worthless.
2. **Re-peg to the touch** when it moves away, instead of posting once and waiting.

Both raise maker share and both raise adverse selection — the fills you keep are the ones
price came back to. `maker-fills-adverse-selection` already measured ~40 bp/day of that
effect on the HIP-3 study. Now that the taker leg finally records a fill price, the two can
be compared directly on live data instead of argued. **Let telemetry accumulate first.**

## Guard

`tests/test_taker_fill_telemetry.py` (7 cases) and three cases added to
`tests/test_maker_first_execution.py`. The telemetry test asserts the stop placement is
still *submitted* while writing no fill row — the invariant that was nearly broken while
fixing it.
