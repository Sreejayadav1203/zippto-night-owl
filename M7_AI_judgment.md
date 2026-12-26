# M7: AI judgment

## Where AI helped
An AI assistant (Claude, by Anthropic) profiled the data, wrote the cleaning SQL, the analysis scripts and the dashboard, and drafted these reports.

## How the output was checked
- The main answers were recomputed with a separate pandas implementation of the cleaning. It matched.
- Row counts were reconciled from the raw file (340,249) to delivered orders (316,981).
- The dashboard was opened in a browser and filtered. Its night and day figures matched the SQL answers.
- Timestamp and refund assumptions were tested on the data rather than taken from the README.

## Where the AI was wrong
**It misread why night orders were falling.** Its first summary said weekly night orders had gone from 3,946 to 3,538 and treated this as evidence against a night habit. It had only looked at both experiment groups together. Splitting by group and week showed the control group flat or slightly up (0.079 to 0.084 orders per user) and the free-delivery group falling (0.108 to 0.084). The fall was the free-delivery novelty wearing off, not paying users losing the habit. This changed the recommendation from closing two cities outright to ending the fee waiver and testing fewer stores.

Two smaller errors were also caught:

- Its first refund-linking check matched none of 10,005 refunds, because refund IDs end in `-R`.
- It compared day orders for customers of night-enabled and other stores, then found customers use about 2.85 stores each, so the groups were not separate. The comparison was dropped.
