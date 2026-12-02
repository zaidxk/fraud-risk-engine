# Evaluation evidence

## Evidence sources

Original saved outputs in `notebooks/exploration.ipynb` were inspected on December 2, 2026. Cell indices below are zero-based. The publication notebook preserves cell order and source, but omits outputs to avoid publishing transaction-level data.

| Evidence | Notebook cells | Status |
| --- | --- | --- |
| Data shape, missingness, duplicates, class counts | 2–4 | Saved output inspected |
| Chronological partition sizes and labels | 8–10 | Saved code/output inspected |
| Validation cost selection | 20–23 | Saved code/output inspected |
| Threshold policy and export | 28, 34 | Code and actual model bundle checked |
| Held-out metrics | 36, 44 | Independently recomputed from saved model |
| 500-request benchmark | 37 | Historical saved measurement |
| SHAP mode comparison | 40 | Historical saved measurement |
| Six request validation cases | 42 | Saved output and fresh in-process check |
| 50-request consistency | 43 | Saved output and fresh in-process check |

## Held-out classification

At blocking threshold 0.29, the saved model re-evaluation reproduced:

| Metric | Value |
| --- | ---: |
| Accuracy | 0.9995084442259752 |
| Precision | 0.8507462686567164 |
| Recall | 0.76 |
| F1 | 0.8028169014084507 |
| Average precision | 0.7986928773084853 |
| Simulated binary cost | 2738.27 |

Confusion matrix: 56,877 true negatives, 10 false positives, 18 false negatives, 57 true positives. Average precision is calculated from continuous scores, not thresholded predictions. The high accuracy should be interpreted in the context of severe class imbalance. The cost comprises 100 assumed false-decline units plus 2,638.27 in missed-fraud Amount; currency and real operational costs are not established.

## Historical local latency

The 500-request benchmark samples validation rows with random state 42, uses one HTTP client against localhost, and warms up with 10 requests. It records server processing and end-to-end timing separately.

| Timing | Mean ms | P95 ms | P99 ms |
| --- | ---: | ---: | ---: |
| Server processing, 500 requests | 14.475 | 15.436 | 15.681 |
| Client round-trip, 500 requests | 16.076 | 17.161 | 17.594 |
| Without SHAP, 100 requests | 16.556 | 17.530 | 22.096 |
| With SHAP, 100 requests | 18.162 | 19.301 | 19.521 |

The SHAP comparison uses the same 100 sampled validation rows in sequential mode, first without then with SHAP. It has no explicit per-mode warm-up. Hardware, background load, and repeated-run variation were not recorded. These measurements were not rerun during documentation work. They establish neither production throughput nor an SLA. The API's latency_ms excludes HTTP transport and portions of request/response handling.

## Fresh functional verification

On December 2, 2026, FastAPI TestClient checks against the local saved bundle passed:

- Valid request: HTTP 200.
- Missing feature, unexpected feature, negative Amount, nonnumeric feature, and empty feature map: HTTP 422 each.
- Fifty identical requests: scores matched under NumPy allclose and one action was returned consistently.
- Explanation request: HTTP 200 with five feature contributions.
- Boundary checks: 0.0999 approves, 0.10 and 0.2899 require step-up, 0.29 blocks.

These fresh tests exercise the application in process, not a live network server. The notebook's original consistency output reports score standard deviation 4.8074e-18 and maximum difference 1.3878e-17. This is floating-point consistency for one repeated input, not proof of reproducibility across environments. Six validation cases include one successful request and five rejection cases; they are not six security attacks.
