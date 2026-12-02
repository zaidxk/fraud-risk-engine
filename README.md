# Real-Time Explainable Financial Fraud Risk Engine

A local fraud-scoring prototype combining a Random Forest classifier, cost-based threshold selection, a three-tier decision policy, and optional SHAP explanations through FastAPI.

The saved model was independently re-evaluated on December 2, 2026 against the local chronological test partition. Results matched the notebook. This is a research and portfolio prototype; production reliability, adversarial resistance, and regulatory compliance have not been established.

## Verified results

| Measure | Result |
| --- | ---: |
| Dataset transactions | 284,807 |
| Held-out test transactions | 56,962 |
| Test fraud transactions | 75 |
| Precision | 0.850746 |
| Recall | 0.760000 |
| F1 | 0.802817 |
| Average precision | 0.798693 |
| Simulated binary-policy cost | 2,738.27 cost units |
| Historical local P95, without SHAP | 17.530 ms |
| Historical local P95, with SHAP | 19.301 ms |

Classification metrics use the **0.29 blocking threshold**. The confusion matrix is `[[56877, 10], [18, 57]]`, with actual classes as rows and predictions as columns, ordered legitimate then fraud. These metrics do not measure the effectiveness of step-up authentication. Cost assumes 10 units per false decline plus the Amount of missed fraud; it is not a realized loss or savings figure.

Latency results are notebook-recorded client round-trip times for 100 sequential local requests per mode, not a concurrency benchmark or service guarantee. See [evaluation evidence](docs/EVALUATION.md).

## Architecture

```text
Local CSV → chronological 60/20/20 split → model comparison
         → validation cost sweep → saved Random Forest bundle
         → FastAPI /score → score + action + optional top-five SHAP contributions
```

The API loads its feature order and thresholds from `models/fraud_model.joblib`:

| Score | Action |
| --- | --- |
| Below 0.10 | APPROVE |
| At least 0.10 and below 0.29 | STEP_UP_AUTH |
| At least 0.29 | BLOCK |

Actions are recommendations returned in JSON. The application does not process payments or perform authentication challenges.

## Run locally

The existing environment was verified with Python 3.13.9. `requirements.txt` matches the verified local environment, including the notebook widget dependencies; a clean installation has not been verified.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p data models
```

Supply an authorized local `data/creditcard.csv` with `Time`, `V1`–`V28`, `Amount`, and `Class`. Data and trained artifacts are intentionally excluded from Git. Dataset provenance and redistribution rights are not recorded in this repository.

To create the model, run `notebooks/exploration.ipynb` with its working directory set to `notebooks/`, through the cell containing `joblib.dump`. The dashboard cells need `import ipywidgets as widgets`, which is missing from the saved notebook, and the `ipywidgets` package included in `requirements.txt`. Skip the two dashboard cells (`threshold_distribution` and slider setup) if that optional UI is not needed. Notebook cells after model export require the API to be running. See [reproduction notes](docs/METHODOLOGY.md).

Once the trusted model bundle exists:

```bash
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/docs` for interactive API documentation, or check `GET /health`.

This synthetic example illustrates the request shape; it is not a real transaction or a model-quality test:

```python
import httpx

features = {"Time": 0.0, **{f"V{i}": 0.0 for i in range(1, 29)}, "Amount": 10.0}
response = httpx.post(
    "http://127.0.0.1:8000/score",
    json={"features": features, "explain": True},
    timeout=30,
)
response.raise_for_status()
print(response.json())
```

Responses contain `risk_score`, `action`, and `latency_ms`; explained responses also include five feature contributions. See [API contract](docs/API.md).

## Project layout

| Path | Purpose |
| --- | --- |
| `app.py` | Implemented API, input checks, policy, and SHAP explanations |
| `notebooks/exploration.ipynb` | Original local research notebook; excluded because outputs include transaction rows |
| `notebooks/exploration.publish.ipynb` | Same cell sources, with outputs and execution metadata removed for publication |
| `requirements.txt` | Existing pinned environment dependencies |
| `train.py`, `benchmark.py`, `explain.py`, `robustness.py` | Empty placeholders; implementation currently lives in the notebook/API |
| `docs/` | Methodology, evidence, API behavior, and publication guidance |

The published notebook can be used in place of the original, with the same working directory and reproduction caveats.

## Limitations

The test set contains only 75 fraud cases. No cross-validation, confidence intervals, drift monitoring, probability calibration, concurrent-load testing, or adversarial evaluation is established. The notebook detects 1,081 duplicate rows but does not remove them. The API has no authentication, rate limiting, or integrated payment controls. SHAP contributions explain model behavior, not causal or legally sufficient reasons for a decision. See [security and publication notes](docs/SECURITY.md).
