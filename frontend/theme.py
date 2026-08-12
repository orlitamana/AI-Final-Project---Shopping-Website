"""
Night Market theme for "Home For You" (Streamlit frontend).

Design concept: an after-dark market stall — deep indigo sky, marigold
string-lights, and paper price-tags. No external photos are used (so it
never depends on network access from inside Docker) — the backgrounds
are pure CSS/SVG.

Usage: call `inject_theme()` once at the top of every page, and optionally
`hero_banner(title, subtitle)` to render the torn-ticket header.
"""

import streamlit as st

# ---- Design tokens -------------------------------------------------
INK = "#14213D"       # deep indigo — hero / sidebar
INK_SOFT = "#1D2E57"
MARIGOLD = "#FFB627"  # string-light accent / primary actions
CORAL = "#EF6461"     # secondary accent / errors / "sold out"
PAPER = "#FBF7EF"     # page background — warm receipt paper
PAPER_DIM = "#F1E8D8"  # cards / secondary surfaces
CHARCOAL = "#1F1B16"  # body text
LINE = "#DCD0B4"      # hairline borders on paper


def _tag_pattern_svg(color: str) -> str:
    """Small inline SVG of a price-tag, tiled as a low-opacity background pattern."""
    color_enc = color.replace("#", "%23")
    return (
        "data:image/svg+xml,"
        "%3Csvg xmlns='http://www.w3.org/2000/svg' width='80' height='80'%3E"
        f"%3Cg fill='none' stroke='{color_enc}' stroke-width='1.5' opacity='0.35'%3E"
        "%3Cpath d='M14 10 L34 10 L34 22 L20 36 L8 24 Z'/%3E"
        "%3Ccircle cx='27' cy='16' r='2'/%3E"
        "%3C/g%3E%3C/svg%3E"
    )


def inject_theme():
    """Inject fonts + global CSS. Safe to call on every page (idempotent)."""
    tag_svg = _tag_pattern_svg(MARIGOLD)

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

        :root {{
            --ink: {INK};
            --ink-soft: {INK_SOFT};
            --marigold: {MARIGOLD};
            --coral: {CORAL};
            --paper: {PAPER};
            --paper-dim: {PAPER_DIM};
            --charcoal: {CHARCOAL};
            --line: {LINE};
        }}

        html, body, [class*="css"] {{
            font-family: 'Inter', sans-serif;
            color: var(--charcoal);
        }}

        .stApp {{
            background-color: var(--paper);
            background-image:
                radial-gradient(circle at 100% 0%, rgba(255,182,39,0.08), transparent 40%);
        }}

        /* ---------- Sidebar: the "night sky" panel ---------- */
        section[data-testid="stSidebar"] {{
            background-color: var(--ink);
            background-image: url("{tag_svg}");
            background-repeat: repeat;
            border-right: 3px solid var(--marigold);
            height: 100vh !important;
            overflow-y: auto !important;
            -webkit-overflow-scrolling: touch !important;
        }}
        section[data-testid="stSidebar"] * {{
            color: #F4EFE2 !important;
        }}
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {{
            font-family: 'Anton', sans-serif;
            letter-spacing: 0.03em;
            color: var(--marigold) !important;
        }}
        section[data-testid="stSidebar"] input,
        section[data-testid="stSidebar"] textarea {{
            color: var(--charcoal) !important;
        }}

        /* ---------- Headings ---------- */
        h1, h2, h3 {{
            font-family: 'Anton', sans-serif;
            letter-spacing: 0.02em;
            color: var(--ink);
        }}

        /* ---------- Buttons: ticket-stub shape ---------- */
        .stButton > button, .stFormSubmitButton > button {{
            background: var(--marigold);
            color: var(--ink) !important;
            border: 2px solid var(--ink);
            border-radius: 4px;
            font-weight: 700;
            font-family: 'Inter', sans-serif;
            letter-spacing: 0.02em;
            box-shadow: 3px 3px 0px var(--ink);
            transition: transform 0.08s ease, box-shadow 0.08s ease;
        }}
        .stButton > button:hover, .stFormSubmitButton > button:hover {{
            transform: translate(1px, 1px);
            box-shadow: 2px 2px 0px var(--ink);
            background: var(--marigold);
            color: var(--ink) !important;
        }}
        .stButton > button[kind="secondary"] {{
            background: var(--paper);
        }}

        /* ---------- Inputs / selects ---------- */
        .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] > div {{
            border-radius: 4px;
            border: 1.5px solid var(--line);
            background-color: #ffffff;
        }}

        /* ---------- Tabs ---------- */
        .stTabs [data-baseweb="tab"] {{
            font-family: 'Anton', sans-serif;
            letter-spacing: 0.02em;
            color: var(--ink);
        }}
        .stTabs [aria-selected="true"] {{
            color: var(--coral) !important;
            border-bottom-color: var(--coral) !important;
        }}

        /* ---------- Dataframe ---------- */
        [data-testid="stDataFrame"] {{
            border: 1.5px solid var(--line);
            border-radius: 6px;
            overflow: hidden;
        }}

        /* ---------- Alerts recolored to match palette ---------- */
        div[data-testid="stAlertContentSuccess"] {{ font-family: 'Inter', sans-serif; }}

        /* ---------- Receipt-style divider ---------- */
        .receipt-divider {{
            height: 14px;
            margin: 0.4rem 0 1.2rem 0;
            background-image: linear-gradient(45deg, var(--paper) 25%, transparent 25%),
                               linear-gradient(-45deg, var(--paper) 25%, transparent 25%);
            background-size: 14px 14px;
            background-color: var(--line);
            opacity: 0.7;
        }}

        /* ---------- Price tag badge (used via st.markdown snippets) ---------- */
        .price-tag {{
            display: inline-block;
            font-family: 'JetBrains Mono', monospace;
            font-weight: 600;
            background: var(--ink);
            color: var(--marigold);
            padding: 2px 10px;
            border-radius: 3px;
            clip-path: polygon(10% 0, 100% 0, 100% 100%, 10% 100%, 0 50%);
            padding-left: 16px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero_banner(title: str, subtitle: str = ""):
    """Renders the torn-ticket hero header used at the top of the main page."""
    st.markdown(
        f"""
        <div style="
            width: 100%;
            box-sizing: border-box;
            display: block;
            background: linear-gradient(135deg, {INK} 0%, {INK_SOFT} 100%);
            background-image:
                url("{_tag_pattern_svg(MARIGOLD)}"),
                linear-gradient(135deg, {INK} 0%, {INK_SOFT} 100%);
            padding: 2.4rem 2rem 2.6rem 2rem;
            border-radius: 10px;
            position: relative;
            margin-bottom: 0.6rem;
        ">
            <div style="
                font-family: 'Anton', sans-serif;
                font-size: 2.6rem;
                letter-spacing: 0.02em;
                color: {MARIGOLD};
                line-height: 1.05;
            ">{title}</div>
            <div style="
                font-family: 'Inter', sans-serif;
                color: #FFFFFF;
                margin-top: 0.5rem;
                font-size: 1.02rem;
                max-width: 640px;
            ">{subtitle}</div>
        </div>
        <div class="receipt-divider"></div>
        """,
        unsafe_allow_html=True,
    )


def price_tag_html(value: str) -> str:
    """Small helper other pages can reuse for inline price badges."""
    return f'<span class="price-tag">{value}</span>'


# ---------------------------------------------------------------------
# Product icons — hand-drawn inline SVGs (no external images, so they
# always render inside Docker with zero network dependency and no
# copyright concerns). Matched to a product by keyword in its name.
# ---------------------------------------------------------------------

_ICON_BODY = {
    "sunglasses": """
        <circle cx="24" cy="34" r="12" fill="none" stroke="currentColor" stroke-width="3"/>
        <circle cx="56" cy="34" r="12" fill="none" stroke="currentColor" stroke-width="3"/>
        <path d="M36 32 h8 M12 30 L4 24 M68 30 L76 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>
    """,
    "sunscreen": """
        <rect x="28" y="18" width="24" height="46" rx="4" fill="none" stroke="currentColor" stroke-width="3"/>
        <rect x="33" y="8" width="14" height="12" rx="2" fill="none" stroke="currentColor" stroke-width="3"/>
        <path d="M33 36 h14 M33 46 h14 M33 56 h9" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>
    """,
    "table": """
        <rect x="10" y="26" width="60" height="7" rx="1.5" fill="none" stroke="currentColor" stroke-width="3"/>
        <path d="M18 33 L14 62 M62 33 L66 62 M30 33 L28 62 M50 33 L52 62" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>
    """,
    "basketball": """
        <circle cx="40" cy="40" r="24" fill="none" stroke="currentColor" stroke-width="3"/>
        <path d="M40 16 V64 M16 40 H64 M21 23 Q40 40 21 57 M59 23 Q40 40 59 57" fill="none" stroke="currentColor" stroke-width="2.5"/>
    """,
    "shoes": """
        <path d="M10 52 h14 c3 -10 10 -18 20 -20 l18 8 c6 3 8 8 8 12 v6 a4 4 0 0 1 -4 4 H14 a4 4 0 0 1 -4 -4 z"
              fill="none" stroke="currentColor" stroke-width="3" stroke-linejoin="round"/>
        <path d="M24 32 L34 44 M34 30 L42 42" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>
    """,
    "headphones": """
        <path d="M14 46 v-6 a26 26 0 0 1 52 0 v6" fill="none" stroke="currentColor" stroke-width="3"/>
        <rect x="8" y="44" width="14" height="20" rx="5" fill="none" stroke="currentColor" stroke-width="3"/>
        <rect x="58" y="44" width="14" height="20" rx="5" fill="none" stroke="currentColor" stroke-width="3"/>
    """,
    "coffee": """
        <path d="M16 30 h38 v20 a19 19 0 0 1 -19 19 a19 19 0 0 1 -19 -19 z" fill="none" stroke="currentColor" stroke-width="3"/>
        <path d="M54 34 h6 a8 8 0 0 1 0 16 h-6" fill="none" stroke="currentColor" stroke-width="3"/>
        <path d="M24 14 q4 6 0 10 M34 14 q4 6 0 10 M44 14 q4 6 0 10" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>
    """,
    "yoga": """
        <rect x="14" y="14" width="52" height="14" rx="6" fill="none" stroke="currentColor" stroke-width="3" transform="rotate(35 40 40)"/>
        <rect x="14" y="14" width="52" height="14" rx="6" fill="none" stroke="currentColor" stroke-width="3" transform="rotate(35 40 40) translate(0 20)" opacity="0"/>
    """,
    "backpack": """
        <rect x="20" y="20" width="40" height="44" rx="10" fill="none" stroke="currentColor" stroke-width="3"/>
        <path d="M28 20 v-6 a4 4 0 0 1 4 -4 h16 a4 4 0 0 1 4 4 v6" fill="none" stroke="currentColor" stroke-width="3"/>
        <path d="M30 34 h20 M35 44 v14" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>
    """,
    "watch": """
        <circle cx="40" cy="40" r="18" fill="none" stroke="currentColor" stroke-width="3"/>
        <path d="M40 30 v10 l8 6" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>
        <path d="M32 22 h16 l-3 -10 h-10 z M32 58 h16 l-3 10 h-10 z" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linejoin="round"/>
    """,
    "hat": """
        <ellipse cx="40" cy="48" rx="30" ry="7" fill="none" stroke="currentColor" stroke-width="3"/>
        <path d="M24 48 a16 16 0 0 1 32 0" fill="none" stroke="currentColor" stroke-width="3"/>
    """,
    "default": """
        <path d="M18 26 h44 l-4 34 a4 4 0 0 1 -4 4 H26 a4 4 0 0 1 -4 -4 z" fill="none" stroke="currentColor" stroke-width="3" stroke-linejoin="round"/>
        <path d="M28 26 v-4 a12 12 0 0 1 24 0 v4" fill="none" stroke="currentColor" stroke-width="3"/>
    """,
}

_KEYWORD_MAP = [
    ("sunglasses", "sunglasses"), ("sunscreen", "sunscreen"),
    ("table", "table"), ("basketball", "basketball"),
    ("shoe", "shoes"), ("headphone", "headphones"),
    ("coffee", "coffee"), ("yoga", "yoga"),
    ("backpack", "backpack"), ("watch", "watch"), ("hat", "hat"),
]


def _icon_key_for(item_name: str) -> str:
    lower = item_name.lower()
    for keyword, key in _KEYWORD_MAP:
        if keyword in lower:
            return key
    return "default"


def product_icon_svg(item_name: str, color: str = INK) -> str:
    """Returns a small inline SVG icon matched to the product name."""
    key = _icon_key_for(item_name)
    body = _ICON_BODY[key]
    return f'<svg viewBox="0 0 80 80" style="color:{color};width:100%;height:100%;">{body}</svg>'


def render_item_grid(items: list, columns: int = 4):
    """
    Renders products as an image-card grid: icon, name, price — instead
    of a plain dataframe. `items` are dicts with name/price/stock/description.
    """
    import streamlit as st

    rows = [items[i:i + columns] for i in range(0, len(items), columns)]
    for row in rows:
        cols = st.columns(columns)
        for col, item in zip(cols, row):
            out_of_stock = item.get("stock", 0) <= 0
            icon = product_icon_svg(item["name"], color=CORAL if out_of_stock else INK)
            stock_label = (
                f'<span style="color:{CORAL};font-weight:700;">Out of stock</span>'
                if out_of_stock
                else f'<span style="color:{INK_SOFT};">{item.get("stock", 0)} in stock</span>'
            )
            opacity = "opacity:0.55;" if out_of_stock else ""
            with col:
                st.markdown(
                    f"""
                    <div style="
                        background: {PAPER_DIM};
                        border: 1.5px solid {LINE};
                        border-radius: 10px;
                        padding: 1rem;
                        margin-bottom: 1rem;
                        text-align: center;
                        {opacity}
                    ">
                        <div style="
                            width: 70px; height: 70px; margin: 0 auto 0.6rem auto;
                            background: {PAPER};
                            border-radius: 50%;
                            display: flex; align-items: center; justify-content: center;
                            padding: 14px;
                            box-sizing: border-box;
                            border: 1.5px dashed {LINE};
                        ">{icon}</div>
                        <div style="
                            font-family:'Inter',sans-serif; font-weight:600;
                            font-size:0.95rem; color:{CHARCOAL}; min-height: 2.4em;
                        ">{item['name']}</div>
                        <div style="margin-top:0.4rem;">
                            {price_tag_html(f"${item['price']:.2f}")}
                        </div>
                        <div style="margin-top:0.4rem; font-size:0.8rem;">{stock_label}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
