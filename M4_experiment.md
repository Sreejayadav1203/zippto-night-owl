# M4: Experiment readout, free night delivery versus control

**Free delivery raised night orders by 14.9% over 8 weeks, but the lift had gone by week 8, and it lowered contribution by ₹7.47 per assigned user.**

42,000 customers were assigned on 28 Sep (launch day). All assigned users are counted, including those who never ordered at night. Intervals are 95%, from two-sided tests with unequal variances; AOV, margin per order and refund rate use the delta method with the customer as the unit.

## 1. Randomisation
Split: 21,098 free, 20,902 control (chi-square p = 0.34). City mix: p = 0.49.

| Before launch (8 weeks) | Free | Control | p | Std. difference |
|---|---|---|---|---|
| Orders per user | 3.408 | 3.414 | 0.83 | −0.002 |
| GMV per user (₹) | 1,961.8 | 1,972.9 | 0.53 | −0.006 |
| Contribution per user (₹) | 331.4 | 333.6 | 0.48 | −0.007 |
| AOV (₹) | 575.7 | 578.5 | 0.13 | −0.016 |
| Share with any order | 86.8% | 85.8% | 0.002 | 0.031 |
| Days since signup | 253.6 | 256.6 | 0.009 | −0.026 |

The last two differ more than chance would suggest, but both are far below the usual 0.1 concern level. Adjusting for pre-period behaviour (section 3) does not change any conclusion.

## 2. Effects, per assigned user unless stated

| Metric | Free | Control | Difference (95% CI) | p |
|---|---|---|---|---|
| Conversion: ordered at night | 21.53% | 21.18% | +0.35 pts (−0.43 to 1.14) | 0.38 |
| Night orders (frequency) | 0.747 | 0.650 | +0.097 (0.067 to 0.126) | <0.001 |
| Day orders | 3.454 | 3.421 | +0.033 (−0.026 to 0.091) | 0.28 |
| All orders | 4.201 | 4.071 | +0.129 (0.064 to 0.195) | <0.001 |
| Night AOV (₹ per order) | 475.54 | 474.54 | +0.99 (−4.21 to 6.19) | 0.71 |
| Night margin per order, before store cost (₹) | 37.26 | 61.99 | −24.73 (−25.87 to −23.59) | <0.001 |
| Night contribution, before store cost (₹) | 27.82 | 40.30 | −12.48 (−14.16 to −10.80) | <0.001 |
| Day contribution (₹) | 336.55 | 331.54 | +5.01 (−1.07 to 11.09) | 0.11 |
| Total contribution (₹) | 364.37 | 371.84 | −7.47 (−13.77 to −1.16) | 0.02 |
| Total contribution after refunds (₹) | 318.89 | 327.66 | −8.77 (−15.02 to −2.53) | 0.006 |
| Night refund rate | 2.70% | 2.73% | −0.03 pts (−0.38 to 0.32) | 0.87 |

The fee waiver makes existing night buyers order more often. It does not clearly bring in new ones. There is no sign it takes orders from daytime.

## 3. Adjusted for pre-period behaviour (CUPED)
Night orders +0.097 (0.067 to 0.126). All orders +0.133 (0.079 to 0.187). Total contribution −₹6.26 (−11.59 to −0.93).

## 4. Novelty effect: yes

| Week after launch | Free | Control | Lift | p |
|---|---|---|---|---|
| 1 | 0.108 | 0.079 | +36.6% | <0.001 |
| 2 | 0.100 | 0.079 | +27.2% | <0.001 |
| 3 | 0.095 | 0.085 | +12.0% | 0.002 |
| 4 | 0.090 | 0.079 | +14.4% | <0.001 |
| 5 | 0.088 | 0.080 | +10.2% | 0.011 |
| 6 | 0.092 | 0.082 | +12.5% | 0.002 |
| 7 | 0.088 | 0.082 | +7.5% | 0.062 |
| 8 | 0.084 | 0.084 | −0.0% | 0.99 |

The free group's extra night orders, weeks 5–8 against weeks 1–4, fell by 0.048 per user relative to control (−0.064 to −0.032, p < 0.001). The control group stayed flat or rose slightly, so paid night demand is holding and the fall in total night orders comes from the fading free-delivery effect. The 14.9% average overstates what free delivery would add from now on.

## Limits
- The test measures the fee waiver, not night delivery itself. Both groups could order at night.
- Week 8 is one week. Its interval still allows a lift of about ±7%.
- Several metrics are tested without a multiple-comparison correction. The night-order, margin and novelty results would survive one; total contribution (p = 0.02) is weaker.
