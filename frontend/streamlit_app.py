import pandas as pd
import streamlit as st

from api_client import get, post, is_logged_in, current_user, logout
from theme import inject_theme, hero_banner, product_icon_svg, price_tag_html, INK, CORAL, INK_SOFT, PAPER, PAPER_DIM, LINE, CHARCOAL

st.set_page_config(page_title="Home For You", page_icon="🛍️", layout="wide")
inject_theme()

# ---------------- Sidebar: Auth ----------------
with st.sidebar:
    st.header("Account")

    if is_logged_in():
        user = current_user()
        st.success(f"Logged in as **{user['username']}**")
        st.caption(f"{user['first_name']} {user['last_name']} · {user['email']}")

        if st.button("Log out"):
            logout()
            st.rerun()

        st.divider()
        if st.button("Delete my account", type="secondary"):
            st.session_state["confirm_delete"] = True

        if st.session_state.get("confirm_delete"):
            st.warning("This will permanently delete your account and all your data.")
            if st.button("Yes, delete permanently", type="primary"):
                try:
                    from api_client import delete
                    delete("/auth/me")
                    logout()
                    st.session_state["confirm_delete"] = False
                    st.success("Account deleted.")
                    st.rerun()
                except RuntimeError as e:
                    st.error(str(e))
    else:
        tab_login, tab_signup = st.tabs(["Login", "Create account"])

        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Log in")
                if submitted:
                    try:
                        data = post("/auth/login", json={"username": username, "password": password})
                        st.session_state["access_token"] = data["access_token"]
                        st.session_state["user"] = data["user"]
                        st.success("Logged in successfully!")
                        st.rerun()
                    except RuntimeError as e:
                        st.error(str(e))

        with tab_signup:
            with st.form("signup_form"):
                first_name = st.text_input("First name")
                last_name = st.text_input("Last name")
                email = st.text_input("Email")
                phone = st.text_input("Phone")
                country = st.text_input("Country")
                city = st.text_input("City")
                new_username = st.text_input("Choose a username")
                new_password = st.text_input("Choose a password", type="password")
                submitted = st.form_submit_button("Create account")
                if submitted:
                    try:
                        data = post("/auth/register", json={
                            "first_name": first_name, "last_name": last_name,
                            "email": email, "phone": phone, "country": country,
                            "city": city, "username": new_username, "password": new_password,
                        })
                        st.session_state["access_token"] = data["access_token"]
                        st.session_state["user"] = data["user"]
                        st.success("Account created! You are now logged in.")
                        st.rerun()
                    except RuntimeError as e:
                        st.error(str(e))

# ---------------- Main heading ----------------
hero_banner(
    "HOME FOR YOU",
    "Browse the stalls, tag your favorites, and let the AI assistant help you pick.",
)

if not is_logged_in():
    st.info("You are browsing as a visitor. Log in or create an account from the sidebar to order items, "
            "save favorites, and chat with the AI assistant.")

# ---------------- Search area ----------------
st.subheader("🔎 Search the stalls")

col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
with col1:
    names_input = st.text_input("Search by name (comma-separated, e.g. 'sun, table')")
with col2:
    stock_op = st.selectbox("Stock filter", ["", ">", "<", "="])
    stock_value = st.number_input("Stock value", min_value=0, value=0, step=1)
with col3:
    price_op = st.selectbox("Price filter", ["", ">", "<", "="])
    price_value = st.number_input("Price value", min_value=0.0, value=0.0, step=1.0)
with col4:
    st.write("")
    st.write("")
    search_clicked = st.button("Search", type="primary")
    clear_clicked = st.button("Clear filters")

if clear_clicked:
    st.rerun()

params = {}
if search_clicked and names_input.strip():
    params["names"] = [w.strip() for w in names_input.split(",") if w.strip()]
if search_clicked and stock_op:
    params["stock_op"] = stock_op
    params["stock_value"] = stock_value
if search_clicked and price_op:
    params["price_op"] = price_op
    params["price_value"] = price_value

# ---------------- Items grid ----------------
st.subheader("🛒 On the tables tonight")

try:
    data = get("/items", params=params if params else None)
    items = data.get("items", [])

    if not items:
        st.warning("No items matched your search. Try different keywords or filters.")
    else:
        num_cols = 4
        cols = st.columns(num_cols)
        for idx, item in enumerate(items):
            with cols[idx % num_cols]:
                item_name = item.get("name", "")
                stock = item.get("stock", 0)
                out_of_stock = stock <= 0
                icon = product_icon_svg(item_name, color=CORAL if out_of_stock else INK)
                stock_html = (
                    f'<span style="color:{CORAL};font-weight:700;">Out of stock</span>'
                    if out_of_stock
                    else f'<span style="color:{INK_SOFT};">{stock} in stock</span>'
                )

                st.markdown(
                    f"""
                    <div style="
                        background:{PAPER_DIM}; border:1.5px solid {LINE}; border-radius:10px;
                        padding:1rem; text-align:center; {'opacity:0.6;' if out_of_stock else ''}
                    ">
                        <div style="
                            width:80px; height:80px; margin:0 auto 0.6rem auto;
                            background:{PAPER}; border-radius:50%;
                            display:flex; align-items:center; justify-content:center;
                            padding:16px; box-sizing:border-box; border:1.5px dashed {LINE};
                        ">{icon}</div>
                        <div style="font-family:'Inter',sans-serif; font-weight:700; font-size:1rem; color:{CHARCOAL}; min-height:2.6em;">
                            {item_name}
                        </div>
                        <div style="margin-top:0.35rem; font-size:1.05rem;">{price_tag_html(f"${item.get('price', 0):.2f}")}</div>
                        <div style="margin-top:0.35rem; font-size:0.82rem;">{stock_html}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.caption(item.get("description", ""))

                if is_logged_in() and not out_of_stock:
                    if st.button("🛒 Order", key=f"order_{item['id']}", use_container_width=True):
                        try:
                            post("/orders/temp/items", json={"item_id": item["id"], "quantity": 1})
                            st.toast(f"Added '{item_name}' to pending order!")
                        except RuntimeError as e:
                            st.error(str(e))
                    if st.button("❤️ Favorite", key=f"fav_{item['id']}", use_container_width=True):
                        try:
                            resp = post("/favorites", json={"item_id": item["id"]})
                            st.toast(resp.get("detail", "Added to favorites."))
                        except RuntimeError as e:
                            st.error(str(e))
                elif is_logged_in() and out_of_stock:
                    st.button("🚫 Unavailable", key=f"dis_{item['id']}", disabled=True, use_container_width=True)

                st.write("")

except Exception as e:
    st.error(f"Failed to fetch items from API: {str(e)}")