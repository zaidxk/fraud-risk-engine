# Methodology and reproduction

## Data and split

`notebooks/exploration.ipynb` loads `../data/creditcard.csv`, sorts by `Time` using pandas' default sort, and resets the index. It retains all rows, including 1,081 reported duplicates. The 30 predictors are Time, V1 through V28, and Amount; Class is the label. No original-feature reconstruction or preprocessing for new raw banking data is provided.

| Partition | Transactions | Legitimate | Fraud |
| --- | ---: | ---: | ---: |
| Training, first 60% | 170,884 | 170,524 | 360 |
| Validation, next 20% | 56,961 | 56,904 | 57 |
| Test, remaining 20% | 56,962 | 56,887 | 75 |

The notebook reports no missing values and 492 fraud labels overall. Chronological ordering avoids a random time mix but does not establish independence across customers, duplicates, or equal-Time boundaries. Dataset provenance and acquisition terms need to be recorded before redistribution.

## Models

The baseline pipeline fits StandardScaler and LogisticRegression on training data, with `max_iter=1000`, `class_weight="balanced"`, and `random_state=42`. The deployed RandomForestClassifier uses 100 estimators, maximum depth 10, balanced class weights, random state 42, and `n_jobs=-1`. Other parameters retain estimator defaults. Decision trees at several depths are exploratory comparisons.

The saved bundle was inspected directly: it contains the Random Forest, the ordered list of 30 features, `auth_threshold=0.10`, and `block_threshold=0.29`. The API uses this bundle rather than notebook slider values. In particular, the dashboard's initial blocking slider value of 0.55 is not the deployed policy.

## Threshold selection and cost

The notebook sweeps 0.01 through 0.99 in 0.01 increments, plus 0.995, 0.999, 0.9999, and 1.0. It selects the minimum validation cost among tested thresholds:

```text
cost = 10 × false positives + sum(Amount for false negatives)
```

The selected Random Forest threshold is 0.29, with validation precision 0.8776, recall 0.7544, F1 0.8113, and simulated cost 4,534.86. The Logistic Regression choice is 0.9999, with 18 false positives versus the forest's 6; both detect 43 validation frauds. Comparing against the untuned logistic baseline would conflate model and policy changes.

The authentication threshold 0.10 is manually specified; the notebook does not establish its optimality. At the saved three-tier thresholds the validation action counts are:

| Action | Legitimate | Fraud |
| --- | ---: | ---: |
| APPROVE | 55,994 | 10 |
| STEP_UP_AUTH | 904 | 4 |
| BLOCK | 6 | 43 |

An optional dashboard models authentication cost and assumed prevention rates. Those hypothetical three-tier costs are distinct from the reported binary-policy test cost. No real authentication outcomes are available.

## Reproducing the workflow

1. Use the project environment and authorized local dataset. Launch the notebook with `notebooks/` as its working directory.
2. Run the data loading, split, model fitting, and threshold evaluation cells in order. The duplicate decision-tree experiment is retained as originally saved.
3. Skip the optional dashboard definition/setup cells, or import ipywidgets as `widgets` before those cells. The requirements now include ipywidgets and its widget extensions; the notebook still omits that import. Jupyter UI installation is also separate from the saved dependency snapshot.
4. Run the explicit AUTH_THRESHOLD/BLOCK_THRESHOLD policy cells, SHAP cells, and joblib export. Ensure `models/` exists. Export overwrites the model bundle, so retain a local backup if comparing versions.
5. Start the API from the repository root. Then run notebook HTTP checks and benchmarks. Test-set evaluation can run without the API after training.

Fresh verification used the existing saved model, not retraining or a clean dependency installation. The original notebook and application source were preserved; the publication notebook retains all cell sources but removes outputs, attachments, and execution metadata. Model artifacts are local-only and must come from a trusted source because loading joblib files can execute code.
