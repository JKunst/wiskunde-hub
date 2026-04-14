"""Vaardigheden – I do / You do oefenpagina (Craig Barton methode)."""
import streamlit as st
import yaml
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.filters import sidebar_filters

st.set_page_config(page_title="Vaardigheden", layout="wide")
st.title("Vaardigheden – I do / You do")

sel = sidebar_filters(key_prefix="va_")


def fmt(text: str) -> str:
    """Force line breaks in markdown by adding trailing double-space."""
    if not text:
        return ""
    return text.replace("\n", "  \n")

# --- Load vaardigheden ---
VAARD_DIR = Path(__file__).resolve().parent.parent / "data" / "vaardigheden"

items = []
if VAARD_DIR.exists():
    for f in sorted(VAARD_DIR.glob("*.yaml")):
        with open(f, encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
            if data and sel.code in data.get("streams", []):
                items.append(data)

# --- Chapter filter ---
hoofdstukken = sorted(set(v.get("hoofdstuk_naam", "Overig") for v in items))
if hoofdstukken:
    gekozen = st.selectbox("Hoofdstuk", hoofdstukken)
    items = [v for v in items if v.get("hoofdstuk_naam") == gekozen]

st.subheader(f"Vaardigheden – {sel.label}")
st.caption(
    "Methode: I do / You do (Craig Barton). "
    "De docent doet de linkeropdracht voor, de leerling maakt de rechter. "
    "Klik op 'Toon uitwerking' om het antwoord te zien."
)

if not items:
    st.info("Geen vaardigheden gevonden voor deze stream en dit hoofdstuk.")
else:
    for v in items:
        st.markdown(f"### {v.get('vaardigheid', 'Vaardigheid')}")

        for pi, paar in enumerate(v.get("paren", [])):
            col_ido, col_youdo = st.columns(2)
            pair_key = f"{v.get('hoofdstuk', 0)}_{pi}"

            with col_ido:
                st.markdown(
                    '<div style="background:#e3f2fd; padding:10px 14px; '
                    'border-radius:8px; border-left:4px solid #1565c0;">'
                    '<strong>I do (docent)</strong></div>',
                    unsafe_allow_html=True,
                )
                st.markdown(fmt(paar.get("ido", "")))
                with st.expander("Toon uitwerking"):
                    st.markdown(fmt(paar.get("ido_uitwerking", "")))

            with col_youdo:
                st.markdown(
                    '<div style="background:#fce4ec; padding:10px 14px; '
                    'border-radius:8px; border-left:4px solid #c62828;">'
                    '<strong>You do (leerling)</strong></div>',
                    unsafe_allow_html=True,
                )
                st.markdown(fmt(paar.get("youdo", "")))
                with st.expander("Toon uitwerking"):
                    st.markdown(fmt(paar.get("youdo_uitwerking", "")))

            st.markdown("")  # spacing

        st.markdown("---")
