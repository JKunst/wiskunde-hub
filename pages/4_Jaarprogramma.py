"""Jaarprogramma – weekplanning 2026-2027 gebaseerd op jaarkalender H4."""
import streamlit as st
import yaml
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.filters import sidebar_filters

st.set_page_config(page_title="Jaarprogramma", layout="wide")
st.title("Jaarprogramma")

sel = sidebar_filters(key_prefix="jp_")

# --- Paths ---
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "jaarprogramma.yaml"

# --- Load data ---
if DATA_FILE.exists():
    with open(DATA_FILE, encoding="utf-8") as f:
        all_data = yaml.safe_load(f) or {}
else:
    all_data = {}

# Use stream code as key, fall back to h4_2627 as default data
data_key = f"{sel.code}_2627"
weeks = all_data.get(data_key, all_data.get("h4_2627", []))

if not weeks:
    st.warning(
        "Geen jaarprogramma data gevonden. "
        "Upload een jaarkalender en genereer het programma opnieuw."
    )
    st.stop()

st.subheader(f"Weekplanning 2026–2027 – {sel.label}")
st.caption(
    "Gebaseerd op de jaarkalender 2025-2026 (H4), verschoven naar 2026-2027. "
    "Vul per lesweek vier vakken in om het programma te plannen."
)

# --- Color coding ---
TYPE_COLORS = {
    "les": "#e8f5e9",
    "deels": "#fff3e0",
    "vrij": "#ffebee",
}
TYPE_LABELS = {
    "les": "Lesweek",
    "deels": "Deels les",
    "vrij": "Geen les",
}

# --- Counters ---
les_count = sum(1 for w in weeks if w["type"] in ("les", "deels"))
filled = sum(1 for w in weeks if w["type"] in ("les", "deels") and any(
    w.get(f"vak{i}") for i in range(1, 5)
))
st.progress(filled / max(les_count, 1), text=f"{filled}/{les_count} lesweken ingevuld")

# --- Display weeks ---
changed = False

for w in weeks:
    wtype = w.get("type", "vrij")
    bg = TYPE_COLORS.get(wtype, "#ffffff")
    week_nr = w.get("week_nr", "?")
    start = w.get("start", "")
    lesdagen = w.get("lesdagen", 0)
    lesweek = w.get("lesweek")
    opm = w.get("opmerkingen_2526", "")

    label_parts = [f"Week {week_nr}"]
    if start:
        label_parts.append(f"({start})")
    label_parts.append(f"– {TYPE_LABELS.get(wtype, wtype)}")
    if lesweek:
        label_parts.append(f"[Lesweek {lesweek}]")
    if lesdagen and wtype != "vrij":
        label_parts.append(f"({lesdagen} lesdagen)")

    label = " ".join(label_parts)

    # Colored header
    st.markdown(
        f'<div style="background:{bg}; padding:4px 12px; '
        f'border-radius:6px; border:1px solid #ddd; margin-bottom:2px;">'
        f'<strong>{label}</strong>'
        f'{"&nbsp;&nbsp;|&nbsp;&nbsp;" + opm if opm else ""}'
        f'</div>',
        unsafe_allow_html=True,
    )

    # Only show input fields for lesson weeks
    if wtype in ("les", "deels"):
        cols = st.columns(4)
        for vi in range(1, 5):
            key = f"vak{vi}"
            form_key = f"jp_{data_key}_{week_nr}_{key}"
            with cols[vi - 1]:
                new_val = st.text_input(
                    f"Vak {vi}",
                    value=w.get(key, ""),
                    key=form_key,
                    label_visibility="collapsed",
                    placeholder=f"Vak {vi}",
                )
                if new_val != w.get(key, ""):
                    w[key] = new_val
                    changed = True

# --- Save button ---
st.markdown("---")
col1, col2 = st.columns([1, 4])
with col1:
    if st.button("Opslaan", type="primary"):
        all_data[data_key] = weeks
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            yaml.dump(all_data, f, allow_unicode=True, sort_keys=False)
        st.success("Jaarprogramma opgeslagen!")
with col2:
    if changed:
        st.caption("Er zijn onopgeslagen wijzigingen.")
