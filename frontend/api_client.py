import os
import requests
import streamlit as st

API_BASE_URL = os.environ.get("API_BASE_URL", "http://backend:8000")


def _headers():
    token = st.session_state.get("access_token")
    if token:
        return {"Authorization": f"Bearer {token}"}
    return {}


def _handle(resp: requests.Response):
    try:
        data = resp.json()
    except ValueError:
        data = {}
    if resp.status_code >= 400:
        detail = data.get("detail", f"Request failed with status {resp.status_code}")
        raise RuntimeError(detail)
    return data


def get(path: str, params=None):
    resp = requests.get(f"{API_BASE_URL}{path}", headers=_headers(), params=params)
    return _handle(resp)


def post(path: str, json=None):
    resp = requests.post(f"{API_BASE_URL}{path}", headers=_headers(), json=json)
    return _handle(resp)


def patch(path: str, json=None):
    resp = requests.patch(f"{API_BASE_URL}{path}", headers=_headers(), json=json)
    return _handle(resp)


def delete(path: str):
    resp = requests.delete(f"{API_BASE_URL}{path}", headers=_headers())
    return _handle(resp)


def is_logged_in() -> bool:
    return bool(st.session_state.get("access_token"))


def current_user():
    return st.session_state.get("user")


def logout():
    st.session_state.pop("access_token", None)
    st.session_state.pop("user", None)
