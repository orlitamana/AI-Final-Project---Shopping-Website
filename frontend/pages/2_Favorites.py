import pandas as pd
import streamlit as st

from api_client import get, delete, is_logged_in
from theme import inject_theme

st.set_page_config(page_title="Home For You – Favorites", page_icon="❤️", layout="wide")
inject_theme()
st.title("❤️ Your Favorite Items")

if not is_logged_in():
    st.warning("Please log in from the main page to view your favorites list.")
    st.stop()

try:
    data = get("/favorites")
    items = data["items"]
except RuntimeError as e:
    st.error(str(e))
    st.stop()

if not items:
    st.info("You haven't added any favorites yet. Go to the main page and add some!")
else:
    df = pd.DataFrame(items)
    df = df.rename(columns={
        "name": "Item name", "price": "Price (USD)", "stock": "In stock", "description": "Description",
    })
    st.dataframe(df[["Item name", "Price (USD)", "In stock", "Description"]], use_container_width=True, hide_index=True)

    st.markdown("##### Remove from favorites")
    for it in items:
        row_col1, row_col2 = st.columns([5, 1])
        with row_col1:
            st.write(f"{it['name']} — ${it['price']:.2f} — {it['stock']} in stock")
        with row_col2:
            if st.button("🗑️ Remove", key=f"remove_fav_{it['id']}"):
                try:
                    delete(f"/favorites/{it['id']}")
                    st.success(f"Removed '{it['name']}' from favorites.")
                    st.rerun()
                except RuntimeError as e:
                    st.error(str(e))
