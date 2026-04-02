"""Shared filter logic for all pages."""
import streamlit as st
from dataclasses import dataclass

NIVEAUS = ["havo", "vwo"]
VAKKEN = ["wiskunde A", "wiskunde B"]
JAREN_PER_NIVEAU = {
    "havo": [4, 5],
    "vwo": [4, 5, 6],
}

# All valid stream codes
STREAMS = [
    "h4wia", "h4wib", "h5wia", "h5wib",
    "v4wia", "v4wib", "v5wia", "v5wib", "v6wia", "v6wib",
]


@dataclass
class Selection:
    niveau: str        # "havo" or "vwo"
    vak: str           # "wiskunde A" or "wiskunde B"
    jaar: int          # 4, 5, or 6
    code: str          # e.g. "h4wia"

    @property
    def label(self) -> str:
        return f"{self.niveau.upper()} {self.jaar} – {self.vak}"


def make_code(niveau: str, jaar: int, vak: str) -> str:
    """Generate stream code like 'h4wia' from components."""
    n = "h" if niveau == "havo" else "v"
    v = "wia" if vak == "wiskunde A" else "wib"
    return f"{n}{jaar}{v}"


def parse_code(code: str) -> dict:
    """Parse 'h4wia' → dict with niveau, jaar, vak."""
    niveau = "havo" if code[0] == "h" else "vwo"
    jaar = int(code[1])
    vak = "wiskunde A" if code[2:] == "wia" else "wiskunde B"
    return {"niveau": niveau, "jaar": jaar, "vak": vak}


def sidebar_filters(key_prefix: str = "") -> Selection:
    """Render sidebar filters and return current selection."""
    st.sidebar.markdown("### Filter")

    niveau = st.sidebar.selectbox(
        "Niveau",
        NIVEAUS,
        format_func=str.upper,
        key=f"{key_prefix}niveau",
    )

    vak = st.sidebar.selectbox(
        "Vak",
        VAKKEN,
        key=f"{key_prefix}vak",
    )

    jaren = JAREN_PER_NIVEAU[niveau]
    jaar = st.sidebar.selectbox(
        "Leerjaar",
        jaren,
        key=f"{key_prefix}jaar",
    )

    code = make_code(niveau, jaar, vak)

    st.sidebar.markdown("---")
    st.sidebar.caption(f"Stream: **{code}**")

    return Selection(niveau=niveau, vak=vak, jaar=jaar, code=code)
