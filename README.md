# Real-Time Explainable Financial Fraud Risk Engine

A portfolio project that scores credit-card transactions for fraud. A Random Forest produces a risk score and a FastAPI service recommends approval, extra verification, or blocking. An optional SHAP explanation shows which inputs raised or lowered the score.

## Run locally

You need Git, Python 3.13 (the project environment used 3.13.9), and a local copy of the [ULB Credit Card Fraud Detection dataset](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud). The repository excludes the transaction CSV and trained model bundle. Follow the dataset provider’s access and use terms.

### 1. Set up the environment

```bash
git clone https://github.com/zaidxk/fraud-risk-engine.git
cd fraud-risk-engine
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install jupyterlab
mkdir -p data models
```

On Windows PowerShell, use `py -3.13 -m venv .venv` to create the environment, `.\.venv\Scripts\Activate.ps1` to activate it, and create the `data` and `models` folders in the repository root.

### 2. Train and export the model

Place the extracted CSV at `data/creditcard.csv`. It should contain `Time`, `V1` through `V28`, `Amount`, and the target column `Class`.

```bash
cd notebooks
python -m jupyterlab
```

Open `exploration.publish.ipynb` and run the cells in order through the cell containing `joblib.dump`. Skip the two optional dashboard cells beginning with **Fun slider code** and **Main decision threshold sliders**. You can also skip the two SHAP plot cells starting with `blocked_indices =` and `X_sample =` if you only need the model export. Run the `import shap` cell.

The export creates `models/fraud_model.joblib` with the fitted model, input feature order, and decision thresholds. Use the bundle you trained locally. Loading an untrusted joblib file can execute code.

### 3. Start the API

In a second terminal, activate the environment and run this from the repository root:

```bash
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open [the interactive API docs](http://127.0.0.1:8000/docs) or check [`GET /health`](http://127.0.0.1:8000/health). Once the service is running, you can return to the notebook to run the HTTP checks and latency benchmarks.

### 4. Score a sample transaction

Run the following in a Python session in the activated environment while the server is running. The example uses synthetic features to demonstrate the request format.

```python
import httpx

features = {"Time": 0.0, "Amount": 10.0}
features.update({f"V{i}": 0.0 for i in range(1, 29)})

response = httpx.post(
    "http://127.0.0.1:8000/score",
    json={"features": features, "explain": True},
    timeout=30,
)
response.raise_for_status()
print(response.json())
```

The response includes `risk_score`, `action`, and `latency_ms`. With `explain` enabled, it also includes the five largest SHAP contributions by absolute size. Positive contributions raise the model score relative to its SHAP baseline, and negative contributions lower it. The dataset's `V1`–`V28` columns are anonymized principal components, so their original transaction variables are unavailable in the public dataset.

| Score | Recommended action |
| --- | --- |
| Below 0.10 | `APPROVE` |
| 0.10 to below 0.29 | `STEP_UP_AUTH` |
| 0.29 and above | `BLOCK` |

The API returns recommendations. Payment processing and customer verification happen outside this prototype.

### Troubleshooting

- If the notebook cannot find `../data/creditcard.csv`, confirm that the CSV is in the repository's `data/` folder and that the notebook runs from `notebooks/`.
- If the API cannot find `models/fraud_model.joblib`, create `models/` and finish the notebook export step before starting the server.
- If `POST /score` returns HTTP 422, verify that the payload includes all 30 features with finite numerical values and a nonnegative `Amount`. Leave the training label `Class` out of the request.

## Training and results

The notebook sorts 284,807 transactions by time and uses a chronological 60/20/20 train, validation, and test split. It compares Logistic Regression with Random Forest and tunes the blocking threshold on validation data using a simulated cost of 10 units per false decline plus the transaction amount of missed fraud. The step-up threshold was set manually.

| Held-out test metric at the 0.29 blocking threshold | Result |
| --- | ---: |
| Transactions | 56,962 |
| Fraud transactions | 75 |
| Fraud transactions flagged for blocking | 57 |
| Legitimate transactions flagged for blocking | 10 |
| Precision | 85.1% |
| Recall | 76.0% |
| F1 | 80.3% |

Average precision across thresholds was **79.9%**.

The notebook recorded client round-trip p95 latency of **17.53 ms without SHAP** and **19.30 ms with SHAP**, over 100 sequential local requests per mode. The project has yet to evaluate concurrent load, adversarial robustness, or the effectiveness of step-up authentication.

## Project files

| File | Purpose |
| --- | --- |
| [`app.py`](app.py) | API routes, validation, decision policy, and SHAP explanations |
| [`notebooks/exploration.publish.ipynb`](notebooks/exploration.publish.ipynb) | Data exploration, training, evaluation, and benchmarks |
| [`requirements.txt`](requirements.txt) | Pinned dependencies from the project environment |
| [`docs/API.md`](docs/API.md) | Request and response contract |
| [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) | Model setup, thresholds, and reproduction notes |
| [`docs/EVALUATION.md`](docs/EVALUATION.md) | Held-out evaluation and latency evidence |
| [`docs/SECURITY.md`](docs/SECURITY.md) | Local usage and publication considerations |

The notebook and API contain the implementation. The standalone `train.py`, `benchmark.py`, `explain.py`, and `robustness.py` files are placeholders.
