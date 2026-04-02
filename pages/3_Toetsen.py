"""Toetsen – build and export tests to Word."""
import streamlit as st
import yaml
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.filters import sidebar_filters

st.set_page_config(page_title="Toetsen", layout="wide")
st.title("Toetsen")

sel = sidebar_filters(key_prefix="toe_")

# --- Load tasks for this stream ---
TAKEN_DIR = Path(__file__).resolve().parent.parent / "data" / "taken"

tasks = []
if TAKEN_DIR.exists():
    for f in sorted(TAKEN_DIR.glob("*.yaml")):
        with open(f, encoding="utf-8") as fh:
            task = yaml.safe_load(fh)
            if task and sel.code in task.get("streams", []):
                tasks.append(task)

st.subheader(f"Toets samenstellen – {sel.label}")

if not tasks:
    st.info("Geen taken beschikbaar voor deze stream. Voeg eerst taken toe via de Taken-pagina.")
else:
    st.markdown("Selecteer opgaven voor de toets:")

    selected = []
    for task in tasks:
        if st.checkbox(
            f"{task['titel']} ({task.get('onderwerp', '–')}, {task.get('moeilijkheid', '–')})",
            key=f"sel_{task['titel']}",
        ):
            selected.append(task)

    if selected:
        st.markdown("---")
        st.markdown(f"**{len(selected)} opgaven geselecteerd**")

        col1, col2 = st.columns(2)
        with col1:
            toets_titel = st.text_input("Toets titel", value=f"Toets {sel.code.upper()}")
        with col2:
            tijdsduur = st.number_input("Tijdsduur (min)", value=90, step=5)

        st.markdown("### Preview")
        for i, task in enumerate(selected, 1):
            st.markdown(f"**Opgave {i}: {task['titel']}**")
            st.markdown(task.get("opgave", task.get("beschrijving", "")))
            st.markdown("---")

        if st.button("Exporteer naar Word", type="primary"):
            try:
                from utils.export_docx import export_toets
                buf = export_toets(toets_titel, sel, selected, tijdsduur)
                st.download_button(
                    "Download Word-bestand",
                    data=buf,
                    file_name=f"{toets_titel.lower().replace(' ', '_')}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            except ImportError:
                st.error("python-docx niet geinstalleerd. Run: `pip install python-docx`")
            except Exception as e:
                st.error(f"Fout bij exporteren: {e}")
    else:
        st.caption("Selecteer minstens een opgave hierboven.")
