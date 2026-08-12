"""
Bonus deliverable: trains and evaluates the churn classifier and future-spend
regressor on the dataset produced by generate_dataset.py, and saves the
trained models to models/.

Run:
    python generate_dataset.py
    python train_model.py
"""
import os
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, roc_auc_score, mean_absolute_error
import joblib

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "training_dataset.csv")
MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")

FEATURE_COLUMNS = [
    "num_orders",
    "total_spent",
    "avg_order_value",
    "days_since_last_order",
    "favorites_count",
]


def main():
    df = pd.read_csv(DATA_PATH)
    X = df[FEATURE_COLUMNS]

    X_train, X_test, y_churn_train, y_churn_test = train_test_split(
        X, df["will_churn"], test_size=0.2, random_state=42
    )
    _, _, y_spend_train, y_spend_test = train_test_split(
        X, df["future_spend"], test_size=0.2, random_state=42
    )

    churn_clf = RandomForestClassifier(n_estimators=200, max_depth=6, random_state=42)
    churn_clf.fit(X_train, y_churn_train)
    churn_preds = churn_clf.predict(X_test)
    churn_proba = churn_clf.predict_proba(X_test)[:, 1]
    print(f"Churn classifier — accuracy: {accuracy_score(y_churn_test, churn_preds):.3f}, "
          f"ROC-AUC: {roc_auc_score(y_churn_test, churn_proba):.3f}")

    spend_reg = RandomForestRegressor(n_estimators=200, max_depth=6, random_state=42)
    spend_reg.fit(X_train, y_spend_train)
    spend_preds = spend_reg.predict(X_test)
    print(f"Spend regressor — MAE: ${mean_absolute_error(y_spend_test, spend_preds):.2f}")

    os.makedirs(MODELS_DIR, exist_ok=True)
    joblib.dump(churn_clf, os.path.join(MODELS_DIR, "churn_model.joblib"))
    joblib.dump(spend_reg, os.path.join(MODELS_DIR, "spend_model.joblib"))
    print(f"Models saved to {MODELS_DIR}")


if __name__ == "__main__":
    main()
