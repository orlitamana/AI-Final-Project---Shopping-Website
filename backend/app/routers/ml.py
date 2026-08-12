import pandas as pd
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.dependencies import get_current_user
from app.ml.features import build_user_features
from app.ml.train import load_models, FEATURE_COLUMNS

router = APIRouter(prefix="/ml", tags=["ML Insights"])

_churn_model, _spend_model = load_models()


@router.get("/predict", response_model=schemas.ChurnPrediction)
def predict_for_current_user(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    features = build_user_features(db, current_user)
    X = pd.DataFrame([features])[FEATURE_COLUMNS]

    churn_probability = float(_churn_model.predict_proba(X)[0][1])
    predicted_spend = float(_spend_model.predict(X)[0])

    return schemas.ChurnPrediction(
        user_id=current_user.id,
        churn_probability=round(churn_probability, 4),
        will_churn=churn_probability >= 0.5,
        predicted_total_spend=round(predicted_spend, 2),
    )
