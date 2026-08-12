"""
Trains two small supervised models used by the /ml API:

1. Churn classifier (RandomForestClassifier) -> probability a user will NOT
   place another order in the next 60 days ("churn").
2. Spend regressor (RandomForestRegressor) -> predicted total amount (USD)
   the user will spend in the next 60 days.

Since this is a course project without months of real historical data, the
models are trained on a synthetically generated but realistic dataset whose
features mirror exactly what we can compute from the production DB
(app/ml/features.py). The dataset is saved to CSV alongside the models so it
can be inspected / reused, per the assignment's bonus requirements.
"""
import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
import joblib

ARTIFACT_DIR = os.path.join(os.path.dirname(__file__), "artifacts")
DATASET_PATH = os.path.join(ARTIFACT_DIR, "training_dataset.csv")
CHURN_MODEL_PATH = os.path.join(ARTIFACT_DIR, "churn_model.joblib")
SPEND_MODEL_PATH = os.path.join(ARTIFACT_DIR, "spend_model.joblib")

FEATURE_COLUMNS = [
    "num_orders",
    "total_spent",
    "avg_order_value",
    "days_since_last_order",
    "favorites_count",
]


def generate_synthetic_dataset(n_users: int = 2000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    num_orders = rng.poisson(lam=4, size=n_users)
    avg_order_value = np.round(rng.normal(loc=60, scale=25, size=n_users).clip(5, 400), 2)
    total_spent = np.round(num_orders * avg_order_value * rng.uniform(0.8, 1.2, size=n_users), 2)
    days_since_last_order = rng.exponential(scale=25, size=n_users).clip(0, 365).astype(int)
    favorites_count = rng.poisson(lam=3, size=n_users)

    # Ground truth churn: users inactive for a long time with few orders are more likely to churn.
    churn_score = (
        0.03 * days_since_last_order
        - 1.5 * num_orders
        - 0.2 * favorites_count
        + rng.normal(0, 5, size=n_users)
    )
    will_churn = (churn_score > np.median(churn_score)).astype(int)

    # Ground truth future spend: loosely correlated with past behaviour.
    future_spend = np.round(
        (total_spent * 0.3 + avg_order_value * 0.5 - days_since_last_order * 0.4).clip(0)
        + rng.normal(0, 15, size=n_users).clip(-20, 40),
        2,
    ).clip(0)

    return pd.DataFrame({
        "num_orders": num_orders,
        "total_spent": total_spent,
        "avg_order_value": avg_order_value,
        "days_since_last_order": days_since_last_order,
        "favorites_count": favorites_count,
        "will_churn": will_churn,
        "future_spend": future_spend,
    })


def train_and_save(force: bool = False) -> None:
    os.makedirs(ARTIFACT_DIR, exist_ok=True)

    if not force and os.path.exists(CHURN_MODEL_PATH) and os.path.exists(SPEND_MODEL_PATH):
        return

    df = generate_synthetic_dataset()
    df.to_csv(DATASET_PATH, index=False)

    X = df[FEATURE_COLUMNS]

    churn_clf = RandomForestClassifier(n_estimators=200, max_depth=6, random_state=42)
    churn_clf.fit(X, df["will_churn"])
    joblib.dump(churn_clf, CHURN_MODEL_PATH)

    spend_reg = RandomForestRegressor(n_estimators=200, max_depth=6, random_state=42)
    spend_reg.fit(X, df["future_spend"])
    joblib.dump(spend_reg, SPEND_MODEL_PATH)


def load_models():
    train_and_save(force=False)
    churn_clf = joblib.load(CHURN_MODEL_PATH)
    spend_reg = joblib.load(SPEND_MODEL_PATH)
    return churn_clf, spend_reg


if __name__ == "__main__":
    train_and_save(force=True)
    print(f"Models trained and saved to {ARTIFACT_DIR}")
