"""Curriculum – view and reorder topics per stream, with methode materials."""
import streamlit as st
import yaml
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.filters import sidebar_filters

st.set_page_config(page_title="Curriculum", layout="wide")
st.title("Curriculum")

sel = sidebar_filters(key_prefix="cur_")

# --- Paths ---
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "curriculum.yaml"
METHODE_DIR = Path(__file__).resolve().parent.parent / "data" / "methode"
METHODE_DIR.mkdir(exist_ok=True)

# --- Load curriculum ---
if DATA_FILE.exists():
    with open(DATA_FILE, encoding="utf-8") as f:
        curriculum = yaml.safe_load(f) or {}
else:
    curriculum = {}

topics = curriculum.get(sel.code, [])

st.subheader(sel.label)

if not topics:
    st.warning(
        f"Nog geen onderwerpen voor **{sel.code}**. "
        "Voeg ze toe in `data/curriculum.yaml`."
    )
else:
    for i, topic in enumerate(topics):
        with st.expander(
            f"{i + 1}. {topic.get('naam', 'Naamloos')}", expanded=(i == 0)
        ):
            st.markdown(topic.get("beschrijving", "*Geen beschrijving*"))
            if topic.get("weken"):
                st.caption(f"Geschatte duur: {topic['weken']} weken")
            if topic.get("notities"):
                st.info(topic["notities"])

            # ── Methode section ──────────────────────────────────
            st.markdown("#### Methode")

            methode_items = topic.get("methode", [])

            if not methode_items:
                st.caption("Nog geen materialen toegevoegd.")
            else:
                for mi, item in enumerate(methode_items):
                    item_type = item.get("type", "tekst")
                    titel = item.get("titel", "Naamloos")

                    if item_type == "tekst":
                        st.markdown(f"**Tekst: {titel}**")
                        st.markdown(item.get("inhoud", ""))

                    elif item_type == "link":
                        url = item.get("url", "")
                        st.markdown(f"**Link: [{titel}]({url})**")

                    elif item_type == "pdf":
                        bestand = item.get("bestand", "")
                        pdf_path = METHODE_DIR / bestand
                        st.markdown(f"**PDF: {titel}**")
                        if pdf_path.exists():
                            with open(pdf_path, "rb") as pf:
                                st.download_button(
                                    f"Download {bestand}",
                                    data=pf.read(),
                                    file_name=bestand,
                                    mime="application/pdf",
                                    key=f"dl_{sel.code}_{i}_{mi}",
                                )
                        else:
                            st.caption(
                                f"Bestand `{bestand}` niet gevonden in "
                                "`data/methode/`. Upload het daar."
                            )

            # ── Add new methode item ─────────────────────────────
            form_key = f"methode_{sel.code}_{i}"
            with st.popover("+ Materiaal toevoegen"):
                m_type = st.selectbox(
                    "Type",
                    ["tekst", "link", "pdf"],
                    key=f"{form_key}_type",
                )
                m_titel = st.text_input("Titel", key=f"{form_key}_titel")

                new_item = None

                if m_type == "tekst":
                    m_inhoud = st.text_area("Inhoud", key=f"{form_key}_inhoud")
                    if st.button("Opslaan", key=f"{form_key}_save"):
                        if m_titel:
                            new_item = {
                                "type": "tekst",
                                "titel": m_titel,
                                "inhoud": m_inhoud,
                            }

                elif m_type == "link":
                    m_url = st.text_input(
                        "URL", placeholder="https://...", key=f"{form_key}_url"
                    )
                    if st.button("Opslaan", key=f"{form_key}_save"):
                        if m_titel and m_url:
                            new_item = {
                                "type": "link",
                                "titel": m_titel,
                                "url": m_url,
                            }

                elif m_type == "pdf":
                    uploaded = st.file_uploader(
                        "PDF uploaden",
                        type=["pdf"],
                        key=f"{form_key}_file",
                    )
                    if st.button("Opslaan", key=f"{form_key}_save"):
                        if m_titel and uploaded:
                            safe_name = (
                                f"{sel.code}_{topic.get('naam', 'topic')}"
                                .lower()
                                .replace(" ", "_")[:30]
                            )
                            filename = f"{safe_name}_{uploaded.name}"
                            save_path = METHODE_DIR / filename
                            save_path.write_bytes(uploaded.getvalue())
                            new_item = {
                                "type": "pdf",
                                "titel": m_titel,
                                "bestand": filename,
                            }

                # Persist new item to YAML
                if new_item:
                    if "methode" not in topic:
                        topic["methode"] = []
                    topic["methode"].append(new_item)
                    curriculum[sel.code][i] = topic
                    with open(DATA_FILE, "w", encoding="utf-8") as f:
                        yaml.dump(
                            curriculum, f, allow_unicode=True, sort_keys=False
                        )
                    st.success(f"'{m_titel}' toegevoegd!")
                    st.rerun()

st.markdown("---")
st.caption(
    "Onderwerpen herschikken? Bewerk `data/curriculum.yaml` direct. "
    "Methode-materialen kun je hierboven per onderwerp toevoegen."
)
