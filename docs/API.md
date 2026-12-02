# API contract

## Startup and health

Run `python -m uvicorn app:app --host 127.0.0.1 --port 8000` from the project root after creating the trusted model bundle. Importing app.py loads that artifact and initializes TreeExplainer even when a request does not ask for an explanation. A missing or incompatible bundle prevents startup.

`GET /health` returns `{"status":"healthy","model":"Random Forest"}`. This is a basic application response, not a readiness probe for downstream payment systems or a model-quality check.

## POST /score

The body has a required `features` dictionary and optional `explain` boolean (default false). The exact feature keys are `Time`, `V1` through `V28`, and `Amount`. Class must not be supplied. The API orders columns using the bundle, so input key order does not matter.

Values are validated as floats by Pydantic; convertible values may be coerced. Missing/unexpected feature names, non-finite numbers, and negative Amount are rejected. Pydantic also rejects malformed types/bodies. Custom checks return 422 with either missing/unexpected lists or an explanatory string; framework errors have a different detail structure. Extra top-level fields are not explicitly forbidden. No feature-range or distribution-shift validation is implemented beyond these checks.

Successful responses contain:

| Field | Meaning |
| --- | --- |
| risk_score | Random Forest class-1 predict_proba output; calibration is not established |
| action | APPROVE, STEP_UP_AUTH, or BLOCK based on saved thresholds |
| latency_ms | Rounded elapsed time inside the handler |
| explanation | Only when requested: five `{feature, contribution}` entries |

Explanations use TreeExplainer and class-1 SHAP values, ranked by absolute contribution. Signed contributions are retained: positive values push toward the model's fraud output and negative values away from it relative to the explainer's baseline. The response omits the baseline and other feature contributions, so the five returned values alone do not reconstruct the score. These are model attributions, not causal explanations.

The endpoint returns a recommendation only. No transaction is blocked and no authentication challenge is executed by this code.
