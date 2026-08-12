import streamlit as st

from api_client import get, is_logged_in
from theme import inject_theme

st.set_page_config(page_title="Home For You – AI Insights", page_icon="📊", layout="wide")
inject_theme()
st.title("📊 AI Insights (Bonus)")
st.caption("A trained machine learning model predicts your churn risk and expected future spend "
           "based on your order history, average order value, recency, and favorites.")

if not is_logged_in():
    st.warning("Please log in from the main page to see your personalized insights.")
    st.stop()

try:
    prediction = get("/ml/predict")
except RuntimeError as e:
    st.error(str(e))
    st.stop()

col1, col2 = st.columns(2)
with col1:
    st.metric("Churn probability", f"{prediction['churn_probability'] * 100:.1f}%")
    st.write("⚠️ Likely to churn" if prediction["will_churn"] else "✅ Likely to stay active")
with col2:
    st.metric("Predicted spend (next 60 days)", f"${prediction['predicted_total_spend']:.2f}")
