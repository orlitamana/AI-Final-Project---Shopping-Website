import pandas as pd
import streamlit as st

from api_client import get, post, patch, delete, is_logged_in
from theme import inject_theme

st.set_page_config(page_title="Home For You – Orders", page_icon="🛒", layout="wide")
inject_theme()
st.title("🛒 Your Orders")

if not is_logged_in():
    st.warning("Please log in from the main page to view and manage your orders.")
    st.stop()

try:
    orders = get("/orders")
except RuntimeError as e:
    st.error(str(e))
    st.stop()

temp_orders = [o for o in orders if o["status"] == "TEMP"]
closed_orders = [o for o in orders if o["status"] == "CLOSE"]

st.subheader("🕓 Pending order")

if not temp_orders:
    st.info("You don't have a pending order yet. Add items from the main page to start one.")
else:
    order = temp_orders[0]
    df = pd.DataFrame(order["items"])
    if not df.empty:
        df["subtotal"] = df["quantity"] * df["price_at_order"]
        df = df.rename(columns={
            "item_name": "Item", "quantity": "Qty",
            "price_at_order": "Unit price", "subtotal": "Subtotal",
        })
        st.dataframe(df[["Item", "Qty", "Unit price", "Subtotal"]], use_container_width=True, hide_index=True)

    st.markdown(f"**Total price: ${order['total_price']:.2f}**")

    new_address = st.text_input("Shipping address", value=order["shipping_address"])
    if st.button("Update address"):
        try:
            patch("/orders/temp/address", json={"shipping_address": new_address})
            st.success("Shipping address updated.")
            st.rerun()
        except RuntimeError as e:
            st.error(str(e))

    st.markdown("##### Remove an item")
    for oi in order["items"]:
        row_col1, row_col2 = st.columns([5, 1])
        with row_col1:
            st.write(f"{oi['item_name']} — Qty {oi['quantity']} — ${oi['price_at_order']:.2f} each")
        with row_col2:
            if st.button("🗑️ Remove", key=f"remove_order_item_{oi['item_id']}"):
                try:
                    delete(f"/orders/temp/items/{oi['item_id']}")
                    st.success(f"Removed '{oi['item_name']}' from your order.")
                    st.rerun()
                except RuntimeError as e:
                    st.error(str(e))

    col1, col2 = st.columns(2)
    with col1:
        if st.button("❌ Delete entire pending order"):
            try:
                delete("/orders/temp")
                st.success("Pending order deleted.")
                st.rerun()
            except RuntimeError as e:
                st.error(str(e))
    with col2:
        if st.button("✅ Purchase order", type="primary"):
            try:
                post("/orders/temp/purchase")
                st.success("Order purchased successfully! 🎉")
                st.rerun()
            except RuntimeError as e:
                st.error(str(e))

st.divider()
st.subheader("📜 Order history")

if not closed_orders:
    st.info("You have no past orders yet.")
else:
    for order in closed_orders:
        with st.expander(f"Order #{order['id']} · {order['order_date']} · ${order['total_price']:.2f}"):
            df = pd.DataFrame(order["items"])
            if not df.empty:
                df["subtotal"] = df["quantity"] * df["price_at_order"]
                df = df.rename(columns={
                    "item_name": "Item", "quantity": "Qty",
                    "price_at_order": "Unit price", "subtotal": "Subtotal",
                })
                st.dataframe(df[["Item", "Qty", "Unit price", "Subtotal"]], use_container_width=True, hide_index=True)
            st.write(f"**Shipping address:** {order['shipping_address']}")
            st.write(f"**Total price:** ${order['total_price']:.2f}")
