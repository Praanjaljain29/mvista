# VISTA CPU Benchmarks — Reference Numbers

All figures below come from the 4-thread CPU research runs performed on
Kaggle. They are **reference numbers only** — they were NOT measured on
this machine. Treat them as orientation, not as validated benchmarks
for the deployed application.

## EXP08 — Visual Encoder (MobileNetV4-Conv-S)

| Metric | Value |
|---|---|
| Median latency per image | 20.44 ms |
| P95 latency per image | 21.56 ms |
| Parameters | 2.49M |
| COCO 80-class object mAP | 25.44% |

## EXP09 — Visual + Temporal (2-layer causal TCN)

| Metric | Value |
|---|---|
| Median latency per 5-frame clip | 54.9 ms |
| Parameters | 3.82M |
| UCF101 13-class top-1 | 37.23% |
| UCF101 13-class top-5 | 84.04% |
| Temporal-order accuracy | 50% (random chance — not validated) |

## EXP10 — One-Pass Video Memory

| Metric | Value |
|---|---|
| Videos processed | 115 |
| Observations stored | 2,235 |
| Temporal segments | 498 |
| Heuristic change points | 158 (cosine distance — not ground truth) |

## EXP12 — Hybrid Retrieval

| Metric | Value |
|---|---|
| Median retrieval latency | 18.50 ms |
| P95 retrieval latency | 23.56 ms |

## Caveats

- The EXP09 temporal-order accuracy of 50% equals random chance; the
  temporal encoder shows no validated ordering ability.
- EXP10 change points are heuristic (cosine-distance) candidates, not
  ground-truth event boundaries.
- EXP12 QA has no ground-truth benchmark.
- These were Kaggle CPU 4-thread research runs, not this machine.
