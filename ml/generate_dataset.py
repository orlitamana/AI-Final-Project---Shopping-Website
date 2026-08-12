"""
Bonus deliverable: generates the synthetic-but-realistic training dataset used
to train the churn / future-spend prediction models exposed by the backend's
`GET /ml/predict` API (see backend/app/ml/train.py for the production copy
that the FastAPI service actually loads at runtime).

Features (mirroring exactly what is computed from the live DB, see
backend/app/ml/features.py):
    - num_orders             : number of CLOSED orders the user has made
    - total_spent            : total USD spent across closed orders
    - avg_order_value        : total_spent / num_orders
    - days_since_last_order  : days since the user's most recent closed order
    - favorites_count        : number of items in the user's favorites list

Targets:
    - will_churn    : 1 if the user is predicted to NOT order again in the
                       next 60 days, else 0
    - future_spend  : predicted USD spend in the next 60 days

Run:
    python generate_dataset.py
Produces: data/training_dataset.csv
"""
import os
import numpy as np
import pandas as pd

OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "data", "training_dataset.csv")


def generate_synthetic_dataset(n_users: int = 2000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    num_orders = rng.poisson(lam=4, size=n_users)
    avg_order_value = np.round(rng.normal(loc=60, scale=25, size=n_users).clip(5, 400), 2)
    total_spent = np.round(num_orders * avg_order_value * rng.uniform(0.8, 1.2, size=n_users), 2)
    days_since_last_order = rng.exponential(scale=25, size=n_users).clip(0, 365).astype(int)
    favorites_count = rng.poisson(lam=3, size=n_users)

    churn_score = (
        0.03 * days_since_last_order
        - 1.5 * num_orders
        - 0.2 * favorites_count
        + rng.normal(0, 5, size=n_users)
    )
    will_churn = (churn_score > np.median(churn_score)).astype(int)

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


if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    df = generate_synthetic_dataset()
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Saved {len(df)} rows to {OUTPUT_PATH}")
