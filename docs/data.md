# Data: sourcing and ranking

## Sourcing

- Use the real source (admin export, analytics, POS, API), never estimates on screen. Save the raw pull next to the
  project (`data/`) so numbers can be re-checked.
- Agree the window first: calendar year, or a rolling year that ends today.
- The hero counter wants a **series** (month-end running totals). If you only have a final total, ask for the
  monthly numbers before inventing a curve.
- Round on screen only where the exact number reads badly; keep the exact one in the caption.

## Ranking the top five (cards)

One metric rewards one kind of player. A combined score is fairer and harder to argue with:

1. Pick 2-4 measures (e.g. participation, size, consistency, revenue).
2. Scale each with `log10(1 + x)` to 0-100 across all candidates (so one giant doesn't flatten everyone).
3. Weight them (the showcase used 50% participation, 30% size, 20% revenue) and sort.
4. Drop internal / house entries, one-offs and the inactive; let the user strike names.

On the card show only friendly derived numbers: an overall rating (60-99), a 5-axis radar 0-10 named for the theme,
and 2 plain counts. Never money, never "top earner", never a metric that makes someone look bad. The back's tagline
is one true fact from the data ("Never missed a month", "53 people per meetup").

## Pictures

Real pictures only: logos from the featured parties (upscale small ones, e.g. Real-ESRGAN), real posters or product
shots for the wall and the top five. Get a yes from every featured party before posting.
