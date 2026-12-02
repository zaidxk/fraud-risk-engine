from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pathlib import Path
import shap
import joblib
import pandas as pd
import numpy as np
import time

app = FastAPI(
    title="Real-Time Fraud Risk Engine",
    version="1.0"
)

# Load trained model
MODEL_PATH = (
    Path(__file__).parent / "models" / "fraud_model.joblib"
)

bundle = joblib.load(MODEL_PATH)

model = bundle["model"]
explainer = shap.TreeExplainer(model)
features = bundle["features"]

AUTH_THRESHOLD = bundle["auth_threshold"]
BLOCK_THRESHOLD = bundle["block_threshold"]


# Expected request format
class Transaction(BaseModel):
    features: dict[str, float]
    explain: bool = False


# Risk decision engine
def risk_action(score):
    if score >= BLOCK_THRESHOLD:
        return "BLOCK"
    elif score >= AUTH_THRESHOLD:
        return "STEP_UP_AUTH"
    return "APPROVE"


# Health check
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "model": "Random Forest"
    }

def explain_prediction(data):

    shap_values = explainer(data)

    contributions = shap_values.values[0, :, 1]

    importance = pd.DataFrame({
        "feature": features,
        "contribution": contributions
    })

    importance["magnitude"] = (
        importance["contribution"].abs()
    )

    importance = importance.sort_values(
        "magnitude",
        ascending=False
    )

    return importance[
        ["feature", "contribution"]
    ].head(5).to_dict(orient="records")
# Transaction scoring endpoint
@app.post("/score")
def score_transaction(transaction: Transaction):

    start = time.perf_counter()

    missing = set(features) - set(transaction.features)
    unexpected = set(transaction.features) - set(features)

    if missing or unexpected:
        raise HTTPException(
            status_code=422,
            detail={
                "missing_features": sorted(missing),
                "unexpected_features": sorted(unexpected)
            }
        )

    data = pd.DataFrame(
        [transaction.features],
        columns=features
    )

    if not np.isfinite(data.to_numpy()).all():
        raise HTTPException(
            status_code=422,
            detail="Features must be finite numbers"
        )

    if data["Amount"].iloc[0] < 0:
        raise HTTPException(
            status_code=422,
            detail="Invalid transaction amount"
        )

    score = float(model.predict_proba(data)[0, 1])

    action = risk_action(score)

    result = {
        "risk_score": score,
        "action": action
    }

    if transaction.explain:
        result["explanation"] = explain_prediction(data)

    latency = (time.perf_counter() - start) * 1000

    result["latency_ms"] = round(latency, 3)

    return result